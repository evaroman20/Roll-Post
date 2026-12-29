from modelos import Sistema
import os

def limpiar_pantalla():
    os.system("cls" if os.name == "nt" else "clear")

def rango(mensaje, minimo = 1, maximo = 20):
    while True:
        try:
            valor = int(input(mensaje))
            if not (minimo <= valor <= maximo):
                print(f"El rango debe estar entre {minimo} y {maximo}.")
                continue
            return valor
        except ValueError:
            print("Introduce un número válido.")

def main():
    sistema = Sistema()
    usuario_actual = None

    while True:
        limpiar_pantalla()
        print("------ROLL & POST (CONSOLA)------")
        print(f"Usuario activo: {usuario_actual or 'Ninguno'}")
        print("1. Registrar / cambiar usuario")
        print("2. Crear personaje")
        print("3. Ver mis personajes")
        print("4. Publicar crónica")
        print("5. Ver tablón")
        print("6. Enviar susurro")
        print("7. Salir")

        opcion = input("Elige una opción: ")

        try:
            if opcion == "1":
                nombre = input("Nombre de usuario: ")
                if nombre not in sistema.usuarios:
                    sistema.registro_usuario(nombre)
                usuario_actual = nombre
                

            elif opcion == "2":
                if not usuario_actual:
                    print("Primero elige un usuario (opcion 1).")
                    continue
                nombre = input("Nombre del personaje: ")
                raza = input("Raza del personaje: ")
                clase = input("Clase del personaje: ")
                nivel = rango("Nivel del personaje (1-20): ", 1, 20)
                sistema.crear_personaje(usuario_actual, nombre, raza, clase, nivel)
                print("Personaje creado.")

            elif opcion == "3":
                if not usuario_actual:
                    print("Primero elige un usuario (opcion 1).")
                    continue
                personajes = sistema.usuarios[usuario_actual].personajes
                if not personajes:
                    print("Aún no hay personajes creados.")
                else:
                    for i, p in enumerate(personajes, start = 1):
                        print(f"{i}. {p.nombre} ({p.raza} {p.clase} Nv.{p.nivel} - {p.obtener_rango()})")

            elif opcion == "4":
                if not usuario_actual:
                    print("Primero elige un usuario (opcion 1).")
                    continue
                cronica = input("Escribe tu crónica: ")
                personaje_elegido = None
                personajes = sistema.usuarios[usuario_actual].personajes

                if personajes:
                    respuesta = input("¿Desea añadir un personaje a su crónica? [S/N]").capitalize()
                    if respuesta == "S":
                        for i, p in enumerate(personajes, start = 1):
                            print(f"{i}. {p.nombre} ({p.raza} {p.clase} Nv.{p.nivel})")
                        elegido = rango("Elige el número del personaje: ", 1, len(personajes))
                        personaje_elegido = personajes[elegido - 1]
                    
                        sistema.publicar(usuario_actual, cronica, personaje_elegido)
                        print("Crónica publicada.")

            elif opcion == "5":
                if not usuario_actual:
                    print("Primero elige un usuario (opcion 1).")
                    continue
                if not sistema.publicaciones:
                    print("El tablón aún está vacío.")
                else:
                    print("---TABLÓN DE CRÓNICAS---")
                    for i, pub in enumerate(sistema.publicaciones, start = 1):
                        print(f"\n[{i}] @{pub.autor}: {pub.contenido}")
                        if pub.personaje:
                            print(f"Personaje: {pub.personaje.nombre} ({pub.personaje.raza} {pub.personaje.clase})")
                        print(f"Likes: {len(pub.likes)} | Comentarios: {len(pub.comentarios)}")

            elif opcion == "6":
                if not usuario_actual:
                    print("Primero elige un usuario (opcion 1).")
                    continue
                destinatario = input("¿A quién quieres enviar el susurro?: ")
                if destinatario not in sistema.usuarios:
                    print("Este usuario no existe.")
                    continue
                contenido = input("Escribe tu susurro: ")
                sistema.enviar_mensaje(usuario_actual, destinatario, contenido)
                print(f"Susurro enviado a @{destinatario}.")

            elif opcion == "7":
                print("Te estaremos esperando.")
                break

            else:
                print("Opción no válida. Elige un número del 1 al 7.")
        
        except Exception as error:
            print(f"Ha ocurrido un error: {error}.")

        input("\nPulsa Enter para continuar...")

if __name__ == "__main__":
    main()
