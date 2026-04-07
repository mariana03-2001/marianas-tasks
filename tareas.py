import json
import os
import sys
from datetime import date

ARCHIVO = os.path.join(os.path.dirname(__file__), "tareas.json")

ROJO = "\033[91m"
RESET = "\033[0m"


def cargar_tareas():
    if not os.path.exists(ARCHIVO):
        return []
    with open(ARCHIVO, "r", encoding="utf-8") as f:
        return json.load(f)


def guardar_tareas(tareas):
    with open(ARCHIVO, "w", encoding="utf-8") as f:
        json.dump(tareas, f, ensure_ascii=False, indent=2)


def agregar(descripcion, fecha_limite=None, prioridad="media"):
    if fecha_limite:
        try:
            date.fromisoformat(fecha_limite)
        except ValueError:
            print("Formato de fecha inválido. Usa YYYY-MM-DD (ej: 2026-04-30).")
            return
    tareas = cargar_tareas()
    nueva = {
        "id": (tareas[-1]["id"] + 1) if tareas else 1,
        "descripcion": descripcion,
        "completada": False,
        "fecha_limite": fecha_limite,
        "prioridad": prioridad,
    }
    tareas.append(nueva)
    guardar_tareas(tareas)
    extra = f" (fecha límite: {fecha_limite})" if fecha_limite else ""
    print(f"Tarea #{nueva['id']} agregada: {descripcion}{extra}")


def _formatear_tarea(t):
    estado = "✓" if t["completada"] else " "
    fecha = t.get("fecha_limite")
    if fecha:
        vencida = not t["completada"] and date.fromisoformat(fecha) < date.today()
        color = ROJO if vencida else ""
        sufijo = " ⚠ VENCIDA" if vencida else ""
        return f"{color}  [{estado}] #{t['id']} {t['descripcion']} (límite: {fecha}){sufijo}{RESET if color else ''}"
    return f"  [{estado}] #{t['id']} {t['descripcion']}"


def ver():
    tareas = cargar_tareas()
    if not tareas:
        print("No hay tareas.")
        return
    for t in tareas:
        print(_formatear_tarea(t))


def pendientes():
    tareas = [t for t in cargar_tareas() if not t["completada"]]
    if not tareas:
        print("No hay tareas pendientes.")
        return
    for t in tareas:
        print(_formatear_tarea(t))


def completar(id_tarea):
    tareas = cargar_tareas()
    for t in tareas:
        if t["id"] == id_tarea:
            t["completada"] = True
            guardar_tareas(tareas)
            print(f"Tarea #{id_tarea} marcada como completada.")
            return
    print(f"No se encontró la tarea #{id_tarea}.")


def eliminar(id_tarea):
    tareas = cargar_tareas()
    nuevas = [t for t in tareas if t["id"] != id_tarea]
    if len(nuevas) == len(tareas):
        print(f"No se encontró la tarea #{id_tarea}.")
        return
    guardar_tareas(nuevas)
    print(f"Tarea #{id_tarea} eliminada.")


def ayuda():
    print("""
Uso: python tareas.py <comando> [argumentos]

Comandos:
  agregar <descripción> [--fecha YYYY-MM-DD]   Agrega una nueva tarea
  ver                                          Muestra todas las tareas
  pendientes                                   Muestra solo las tareas pendientes
  completar <id>                               Marca una tarea como completada
  eliminar <id>                                Elimina una tarea
""")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        ayuda()
        sys.exit(0)

    comando = sys.argv[1]

    if comando == "agregar":
        if len(sys.argv) < 3:
            print("Uso: python tareas.py agregar <descripción> [--fecha YYYY-MM-DD]")
        else:
            args = sys.argv[2:]
            fecha = None
            if "--fecha" in args:
                idx = args.index("--fecha")
                if idx + 1 < len(args):
                    fecha = args[idx + 1]
                    args = args[:idx] + args[idx + 2:]
                else:
                    print("Falta la fecha después de --fecha.")
                    sys.exit(1)
            agregar(" ".join(args), fecha)

    elif comando == "ver":
        ver()

    elif comando == "pendientes":
        pendientes()

    elif comando == "completar":
        if len(sys.argv) < 3:
            print("Uso: python tareas.py completar <id>")
        else:
            completar(int(sys.argv[2]))

    elif comando == "eliminar":
        if len(sys.argv) < 3:
            print("Uso: python tareas.py eliminar <id>")
        else:
            eliminar(int(sys.argv[2]))

    else:
        print(f"Comando desconocido: '{comando}'")
        ayuda()
