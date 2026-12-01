#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Validador de cuadrantes de turnos
=================================

Comprueba con cálculos exactos (sin IA) un cuadrante semanal en CSV.
Solo usa la librería estándar de Python (3.9 o superior): no hay que instalar nada.

USO RÁPIDO (desde la carpeta raíz del repositorio)
--------------------------------------------------
    python scripts/validar_cuadrante.py \\
        --empleados examples/plantilla_empleados.csv \\
        --turnos examples/cuadrante_generado.csv \\
        --demanda examples/prevision_demanda_semana.csv

En Windows (PowerShell) escríbelo en una sola línea, sin las barras invertidas.
Según tu sistema, el comando puede ser "python", "python3" o "py".

FORMATO DEL CSV DE TURNOS
-------------------------
Pídeselo al agente escribiendo: EXPORTAR CSV

    id,nombre,dia,puesto,hora_inicio,hora_fin
    E01,Lucía Romero,Viernes,Sala,12:00,16:00
    E01,Lucía Romero,Viernes,Sala,20:00,00:00

  - Una fila por tramo. Un turno partido son DOS filas con el mismo día.
  - Los días libres no se escriben.
  - Si un turno acaba de madrugada, pon la hora real (00:00, 01:30...) y el día en
    el que EMPIEZA la jornada. Si la hora de fin es menor o igual que la de inicio,
    el script entiende que acaba al día siguiente. Los tramos que empiezan ya de
    madrugada (después de las 00:00) pertenecen al nuevo día.
  - "puesto" y "nombre" solo son informativos, salvo con --demanda: entonces
    "puesto" es obligatorio y debe coincidir con las columnas min_* de ese CSV.
  - Vale coma o punto y coma como separador (Excel en español usa punto y coma).

QUÉ COMPRUEBA
-------------
  ERROR (incumplimiento de una regla)
    - El empleado supera sus horas de contrato.
    - Hay menos de 12 h de descanso entre el final de una jornada y el inicio de
      la siguiente. La pausa de un turno partido NO cuenta como descanso entre
      jornadas. Con --anterior también se revisa el paso de domingo a lunes.
    - Se superan las 9 h de trabajo en una jornada.
    - Tiene menos de 2 días libres en la semana.
    - Hay tramos solapados o empleados que no están en la plantilla.
  AVISO (conviene revisarlo)
    - El empleado no llega a sus horas de contrato.
    - No hay 36 h seguidas de descanso dentro de la semana.
    - Se trabaja en un día libre preferido.
    - Falta personal en alguna franja (solo con --demanda).

QUÉ NO COMPRUEBA
----------------
  - El texto libre de "disponibilidad_y_restricciones" ni si una persona puede
    cubrir un puesto distinto al suyo. Eso tiene que revisarlo una persona.
  - El convenio colectivo, las pausas, los festivos, el trabajo nocturno ni el
    de menores. Este script no sustituye a tu asesoría laboral.

OPCIONES
--------
    --anterior FICHERO       cuadrante de la semana anterior (mismo formato)
    --descanso-min 12        horas mínimas entre jornadas
    --max-horas-dia 9        horas máximas por jornada
    --min-dias-libres 2      días libres mínimos por semana
    --descanso-semanal 36    horas seguidas de descanso semanal
    --tolerancia 0           margen en horas sobre el contrato (0.25 = 15 min)
    --estricto               los avisos también hacen fallar la validación
    --json                   resultado en JSON (para n8n, Make o tus scripts)

CÓDIGOS DE SALIDA
-----------------
    0 = válido    1 = hay incumplimientos    2 = no se han podido leer los datos
"""

import argparse
import csv
import json
import sys
import unicodedata

DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MIN_DIA = 24 * 60
MIN_SEMANA = 7 * MIN_DIA


class ErrorDatos(Exception):
    """Los ficheros de entrada no se pueden interpretar."""


# --------------------------------------------------------------------------
# Lectura de datos
# --------------------------------------------------------------------------

def normalizar(texto):
    """Minúsculas, sin tildes y sin espacios sobrantes: 'Miércoles ' -> 'miercoles'."""
    descompuesto = unicodedata.normalize("NFD", (texto or "").strip().lower())
    return "".join(c for c in descompuesto if unicodedata.category(c) != "Mn")


INDICE_DIA = {normalizar(dia): i for i, dia in enumerate(DIAS)}


def leer_csv(ruta, obligatorias):
    """Devuelve [(número_de_línea, fila)] y acepta los CSV que genera Excel en español."""
    texto = None
    for codificacion in ("utf-8-sig", "cp1252"):
        try:
            with open(ruta, encoding=codificacion, newline="") as fichero:
                texto = fichero.read()
            break
        except UnicodeDecodeError:
            continue
        except OSError as error:
            raise ErrorDatos(f"No se puede abrir '{ruta}': {error.strerror}") from error
    if texto is None:
        raise ErrorDatos(f"{ruta}: codificación no reconocida; guárdalo como CSV UTF-8.")
    if not texto.strip():
        raise ErrorDatos(f"{ruta}: el fichero está vacío.")

    lineas = texto.splitlines()
    separador = ";" if lineas[0].count(";") > lineas[0].count(",") else ","
    lector = csv.DictReader(lineas, delimiter=separador)
    lector.fieldnames = [normalizar(columna) for columna in lector.fieldnames or []]

    faltan = [columna for columna in obligatorias if columna not in lector.fieldnames]
    if faltan:
        raise ErrorDatos(f"{ruta}: faltan las columnas {', '.join(faltan)}.")

    filas = []
    for fila in lector:
        # Con una coma sin comillas dentro de un texto, las columnas se desplazan
        # y se validarían datos equivocados: es mejor parar.
        if None in fila or None in fila.values():
            raise ErrorDatos(
                f"{ruta}, línea {lector.line_num}: el número de columnas no coincide con la "
                "cabecera. Si un texto contiene el separador, ponlo entre comillas dobles."
            )
        if any(valor.strip() for valor in fila.values()):
            filas.append((lector.line_num, fila))
    return filas


def a_numero(texto, donde):
    """Convierte '37,5' o '37.5' en un número no negativo."""
    try:
        valor = float(texto.strip().replace(",", "."))
    except ValueError:
        valor = -1.0
    if not 0 <= valor < float("inf"):
        raise ErrorDatos(f"{donde}: '{texto}' no es un número válido.")
    return valor


def a_minutos(texto, donde):
    """Convierte 'HH:MM' en minutos desde las 00:00."""
    partes = texto.strip().split(":")
    if len(partes) == 2 and all(p.isascii() and p.isdigit() for p in partes):
        horas, minutos = int(partes[0]), int(partes[1])
        if minutos < 60 and (horas < 24 or (horas == 24 and minutos == 0)):
            return horas * 60 + minutos
    raise ErrorDatos(f"{donde}: '{texto}' no es una hora válida (usa HH:MM).")


def a_dia(texto, donde):
    """Convierte el nombre de un día en su índice (Lunes = 0)."""
    clave = normalizar(texto)
    if clave not in INDICE_DIA:
        raise ErrorDatos(f"{donde}: '{texto}' no es un día válido (Lunes a Domingo).")
    return INDICE_DIA[clave]


def a_intervalo(fila, donde):
    """Devuelve (día, inicio, fin), en minutos desde el lunes a las 00:00."""
    dia = a_dia(fila["dia"], donde)
    inicio = a_minutos(fila["hora_inicio"], donde)
    fin = a_minutos(fila["hora_fin"], donde)
    if inicio == MIN_DIA:
        raise ErrorDatos(f"{donde}: para empezar a medianoche, usa 00:00 del día siguiente.")
    if fin <= inicio:
        fin += MIN_DIA
    return dia, dia * MIN_DIA + inicio, dia * MIN_DIA + fin


def cargar_empleados(ruta):
    empleados = {}
    for linea, fila in leer_csv(ruta, ["id", "nombre", "horas_contrato_semanal"]):
        donde = f"{ruta}, línea {linea}"
        identificador = fila["id"].strip()
        if not identificador or identificador in empleados:
            raise ErrorDatos(f"{donde}: id vacío o repetido ('{identificador}').")
        preferidos = (fila.get("dias_libres_preferidos") or "").split("|")
        empleados[identificador] = {
            "nombre": fila["nombre"].strip(),
            "contrato": a_numero(fila["horas_contrato_semanal"], donde),
            "preferidos": [a_dia(dia, donde) for dia in preferidos if dia.strip()],
        }
    if not empleados:
        raise ErrorDatos(f"{ruta}: no contiene empleados.")
    return empleados


def cargar_turnos(ruta, con_puesto=False):
    """Devuelve {id: [tramo, ...]} con los tramos ordenados por hora de inicio."""
    columnas = ["id", "dia", "hora_inicio", "hora_fin"] + (["puesto"] if con_puesto else [])
    turnos = {}
    for linea, fila in leer_csv(ruta, columnas):
        dia, inicio, fin = a_intervalo(fila, f"{ruta}, línea {linea}")
        turnos.setdefault(fila["id"].strip(), []).append({
            "dia": dia, "inicio": inicio, "fin": fin,
            "puesto": normalizar(fila.get("puesto")),
        })
    if not turnos:
        raise ErrorDatos(f"{ruta}: no contiene turnos.")
    for tramos in turnos.values():
        tramos.sort(key=lambda tramo: (tramo["inicio"], tramo["fin"]))
    return turnos


def cargar_demanda(ruta):
    franjas = []
    for linea, fila in leer_csv(ruta, ["dia", "franja", "hora_inicio", "hora_fin"]):
        donde = f"{ruta}, línea {linea}"
        dia, inicio, fin = a_intervalo(fila, donde)
        minimos = {
            columna[len("min_"):]: a_numero(valor, donde)
            for columna, valor in fila.items() if columna.startswith("min_")
        }
        if not minimos:
            raise ErrorDatos(f"{ruta}: no hay columnas min_* (por ejemplo, min_sala).")
        franjas.append({
            "dia": dia, "franja": fila["franja"].strip(), "inicio": inicio, "fin": fin,
            "nivel": (fila.get("nivel_demanda") or "").strip(), "minimos": minimos,
        })
    if not franjas:
        raise ErrorDatos(f"{ruta}: no contiene franjas.")
    return franjas


# --------------------------------------------------------------------------
# Comprobaciones
# --------------------------------------------------------------------------

def horas(minutos):
    return round(minutos / 60, 2)


def agrupar_jornadas(tramos):
    """Une los tramos de un mismo día: un turno partido es una sola jornada."""
    jornadas = {}
    for tramo in tramos:
        jornada = jornadas.setdefault(
            tramo["dia"],
            {"dia": tramo["dia"], "inicio": tramo["inicio"], "fin": tramo["fin"], "minutos": 0},
        )
        jornada["inicio"] = min(jornada["inicio"], tramo["inicio"])
        jornada["fin"] = max(jornada["fin"], tramo["fin"])
        jornada["minutos"] += tramo["fin"] - tramo["inicio"]
    return [jornadas[dia] for dia in sorted(jornadas)]


def mayor_descanso(jornadas, desde):
    """Mayor descanso seguido, en minutos, desde 'desde' hasta el domingo a las 24:00."""
    mayor, ultimo_fin = 0, desde
    for jornada in jornadas:
        mayor = max(mayor, jornada["inicio"] - ultimo_fin)
        ultimo_fin = max(ultimo_fin, jornada["fin"])
    return max(mayor, MIN_SEMANA - ultimo_fin)


def revisar_empleado(identificador, empleado, tramos, fin_anterior, reglas):
    """Devuelve (fila de auditoría, lista de incidencias) de una persona."""
    incidencias = []

    def anotar(nivel, regla, mensaje):
        incidencias.append({
            "nivel": nivel, "regla": regla, "id": identificador,
            "mensaje": f"{identificador} {empleado['nombre']}: {mensaje}",
        })

    jornadas = agrupar_jornadas(tramos)

    # 1. Horas asignadas frente a horas de contrato
    asignadas = sum(jornada["minutos"] for jornada in jornadas) / 60
    diferencia = asignadas - empleado["contrato"]
    if abs(diferencia) > reglas.tolerancia + 1e-9:
        nivel, palabra = ("ERROR", "de más") if diferencia > 0 else ("AVISO", "de menos")
        anotar(nivel, "horas_contrato",
               f"{asignadas:g} h asignadas y {empleado['contrato']:g} h de contrato "
               f"({abs(diferencia):g} h {palabra}).")

    # 2. Tramos solapados. Se guarda el final más tardío para detectar también
    #    los tramos contenidos dentro de otro que no es el inmediatamente anterior.
    fin_mas_tardio = None
    for tramo in tramos:
        if fin_mas_tardio is not None and tramo["inicio"] < fin_mas_tardio:
            anotar("ERROR", "solape", f"tiene tramos solapados el {DIAS[tramo['dia']].lower()}.")
        fin_mas_tardio = max(fin_mas_tardio or 0, tramo["fin"])

    # 3. Horas máximas por jornada
    for jornada in jornadas:
        if jornada["minutos"] > reglas.max_horas_dia * 60:
            anotar("ERROR", "horas_dia",
                   f"{horas(jornada['minutos']):g} h el {DIAS[jornada['dia']].lower()} "
                   f"(máximo {reglas.max_horas_dia:g} h).")

    # 4. Descanso entre jornadas, incluido el paso desde la semana anterior
    previo, nombre_previo = fin_anterior, "la semana anterior"
    for jornada in jornadas:
        if previo is not None and jornada["inicio"] - previo < reglas.descanso_min * 60:
            anotar("ERROR", "descanso_jornadas",
                   f"{horas(jornada['inicio'] - previo):g} h de descanso entre {nombre_previo} "
                   f"y el {DIAS[jornada['dia']].lower()} (mínimo {reglas.descanso_min:g} h).")
        previo, nombre_previo = jornada["fin"], f"el {DIAS[jornada['dia']].lower()}"

    # 5. Días libres y descanso semanal seguido
    trabajados = {jornada["dia"] for jornada in jornadas}
    libres = [i for i in range(7) if i not in trabajados]
    if len(libres) < reglas.min_dias_libres:
        anotar("ERROR", "dias_libres",
               f"{len(libres)} día(s) libre(s) (mínimo {reglas.min_dias_libres}).")
    # Sin la semana anterior se cuenta desde el lunes a las 00:00. Con ella, desde que
    # acabó la última jornada, pero sin reutilizar descanso anterior a esta semana.
    descanso = mayor_descanso(jornadas, max(0, fin_anterior or 0))
    if descanso < reglas.descanso_semanal * 60:
        anotar("AVISO", "descanso_semanal",
               f"su mayor descanso seguido dentro de la semana es de {horas(descanso):g} h "
               f"(referencia: {reglas.descanso_semanal:g} h).")

    # 6. Días libres preferidos
    incumplidos = [DIAS[i] for i in empleado["preferidos"] if i in trabajados]
    if incumplidos:
        anotar("AVISO", "libres_preferidos",
               f"trabaja en un día libre preferido ({', '.join(incumplidos)}).")

    auditoria = {
        "id": identificador, "nombre": empleado["nombre"],
        "horas_contrato": empleado["contrato"], "horas_asignadas": round(asignadas, 2),
        "diferencia": round(diferencia, 2), "dias_libres": [DIAS[i] for i in libres],
    }
    return auditoria, incidencias


def cubre(tramos, puesto, inicio, fin):
    """Indica si los tramos de un puesto cubren la franja completa, sin huecos."""
    cubierto_hasta = inicio
    for tramo in tramos:  # ya vienen ordenados por hora de inicio
        if tramo["puesto"] == puesto and tramo["inicio"] <= cubierto_hasta:
            cubierto_hasta = max(cubierto_hasta, tramo["fin"])
    return cubierto_hasta >= fin


def revisar_cobertura(turnos, franjas):
    """Compara el personal que cubre cada franja completa con el mínimo exigido."""
    incidencias = []
    for franja in franjas:
        for puesto, minimo in franja["minimos"].items():
            hay = sum(
                cubre(tramos, puesto, franja["inicio"], franja["fin"])
                for tramos in turnos.values()
            )
            if hay < minimo:
                verbo = "falta" if minimo - hay == 1 else "faltan"
                nivel = f" [demanda {franja['nivel'].lower()}]" if franja["nivel"] else ""
                incidencias.append({
                    "nivel": "AVISO", "regla": "cobertura", "id": None,
                    "mensaje": f"{DIAS[franja['dia']]} {franja['franja']}{nivel}: "
                               f"{puesto.capitalize()} tiene {hay} de {minimo:g} personas "
                               f"({verbo} {minimo - hay:g}).",
                })
    return incidencias


def validar(empleados, turnos, franjas, anteriores, reglas):
    """Ejecuta todas las comprobaciones y devuelve el resultado como diccionario."""
    incidencias, auditoria = [], []
    for identificador in turnos:
        if identificador not in empleados:
            incidencias.append({
                "nivel": "ERROR", "regla": "empleado_desconocido", "id": identificador,
                "mensaje": f"'{identificador}' tiene turnos, pero no está en la plantilla.",
            })

    for identificador, empleado in empleados.items():
        previos = anteriores.get(identificador)
        fin_anterior = max(t["fin"] for t in previos) - MIN_SEMANA if previos else None
        fila, nuevas = revisar_empleado(
            identificador, empleado, turnos.get(identificador, []), fin_anterior, reglas
        )
        auditoria.append(fila)
        incidencias.extend(nuevas)

    conocidos = {i: tramos for i, tramos in turnos.items() if i in empleados}
    incidencias.extend(revisar_cobertura(conocidos, franjas))

    errores = [i for i in incidencias if i["nivel"] == "ERROR"]
    avisos = [i for i in incidencias if i["nivel"] == "AVISO"]
    return {
        "valido": not errores and not (reglas.estricto and avisos),
        "errores": errores, "avisos": avisos, "auditoria": auditoria,
    }


# --------------------------------------------------------------------------
# Salida por pantalla
# --------------------------------------------------------------------------

def imprimir_informe(resultado, hay_demanda, hay_anterior):
    print("\nAUDITORÍA DE HORAS")
    print(f"{'ID':<6}{'Nombre':<22}{'Contrato':>9}{'Asignadas':>11}{'Dif.':>7}  Días libres")
    print("-" * 84)
    for fila in resultado["auditoria"]:
        diferencia = f"{fila['diferencia']:+g}" if fila["diferencia"] else "0"
        print(f"{fila['id']:<6}{fila['nombre'][:21]:<22}{fila['horas_contrato']:>9g}"
              f"{fila['horas_asignadas']:>11g}{diferencia:>7}  "
              f"{', '.join(fila['dias_libres']) or 'ninguno'}")

    for titulo, clave in (("ERRORES", "errores"), ("AVISOS", "avisos")):
        print(f"\n{titulo} ({len(resultado[clave])})")
        for incidencia in resultado[clave]:
            print(f"  - {incidencia['mensaje']}")
        if not resultado[clave]:
            print("  Ninguno.")

    print()
    if not hay_anterior:
        print("Nota: sin --anterior no se revisa el descanso entre el domingo pasado y este lunes.")
    if not hay_demanda:
        print("Nota: sin --demanda no se revisa la cobertura por puesto.")
    print("Nota: la disponibilidad en texto libre y el convenio debe revisarlos una persona.")
    print(f"\nRESULTADO: {'VÁLIDO' if resultado['valido'] else 'NO VÁLIDO'}")


def leer_argumentos(argumentos=None):
    def no_negativo(texto):
        try:
            return a_numero(texto, "valor")
        except ErrorDatos as error:
            raise argparse.ArgumentTypeError(str(error)) from error

    parser = argparse.ArgumentParser(
        description="Valida un cuadrante semanal: horas de contrato, descansos y cobertura.",
        epilog="Las instrucciones completas están al principio de este fichero.",
    )
    parser.add_argument("--empleados", required=True, help="CSV de la plantilla")
    parser.add_argument("--turnos", required=True, help="CSV del cuadrante que se va a validar")
    parser.add_argument("--demanda", help="CSV de previsión, para revisar la cobertura")
    parser.add_argument("--anterior", help="CSV del cuadrante de la semana anterior")
    parser.add_argument("--descanso-min", type=no_negativo, default=12.0)
    parser.add_argument("--max-horas-dia", type=no_negativo, default=9.0)
    parser.add_argument("--min-dias-libres", type=int, choices=range(8), default=2)
    parser.add_argument("--descanso-semanal", type=no_negativo, default=36.0)
    parser.add_argument("--tolerancia", type=no_negativo, default=0.0)
    parser.add_argument("--estricto", action="store_true", help="los avisos también hacen fallar")
    parser.add_argument("--json", action="store_true", help="muestra el resultado en JSON")
    return parser.parse_args(argumentos)


def main(argumentos=None):
    # Evita problemas con las tildes en la consola de Windows.
    for flujo in (sys.stdout, sys.stderr):
        if hasattr(flujo, "reconfigure"):
            flujo.reconfigure(encoding="utf-8")

    opciones = leer_argumentos(argumentos)
    try:
        empleados = cargar_empleados(opciones.empleados)
        turnos = cargar_turnos(opciones.turnos, con_puesto=bool(opciones.demanda))
        franjas = cargar_demanda(opciones.demanda) if opciones.demanda else []
        anteriores = cargar_turnos(opciones.anterior) if opciones.anterior else {}
    except (ErrorDatos, csv.Error) as error:
        if opciones.json:
            print(json.dumps({"valido": False, "error_datos": str(error)}, ensure_ascii=False))
        else:
            print(f"No se han podido leer los datos. {error}", file=sys.stderr)
        return 2

    resultado = validar(empleados, turnos, franjas, anteriores, opciones)
    if opciones.json:
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
    else:
        imprimir_informe(resultado, bool(opciones.demanda), bool(opciones.anterior))
    return 0 if resultado["valido"] else 1


if __name__ == "__main__":
    sys.exit(main())
