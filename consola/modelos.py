class Personaje():
    _RANGOS_NIVEL = (
        (5, "Carne de Goblin"),
        (10, "Cazarratas de Taberna"),
        (15, "Terror de Mazmorras"),
    )

    def __init__(self, nombre, raza,  clase, nivel, atributos = None, es_publico = True):
        self.nombre = nombre
        self.raza = raza
        self.clase = clase
        self.nivel = nivel
        self.es_publico = es_publico
        self.atributos = atributos or {
            "FUE": 10,
            "INT": 10,
            "DES": 10,
            "SAB": 10,
            "CON": 10,
            "CAR": 10,
        }

    def obtener_rango(self):
        for  limite, titulo in self._RANGOS_NIVEL:
            if self.nivel < limite:
                return titulo
        return "Leyenda del Crítico"

    @staticmethod
    def calcular_modificador(valor):
        return (valor - 10) // 2


class Publicacion():

    def __init__(self, autor, contenido, personaje):
        self.autor = autor
        self.contenido = contenido
        self.personaje = personaje
        self.likes = set()
        self.comentarios = []

    def dar_like(self, username):
        if username in self.likes:
            self.likes.remove(username)
        else:
            self.likes.add(username)

    def escribir_comentario(self, username, texto):
        self.comentarios.append((username, texto))


class Mensaje():

    def __init__(self, remitente, destinatario, contenido):
        self.remitente = remitente
        self.destinatario = destinatario
        self.contenido = contenido


class Usuario():

    def __init__(self, username, bio = ""):
        self.username = username
        self.bio = bio
        self.personajes = []


class Sistema():

    def __init__(self):
        self.usuarios = {}
        self.publicaciones = []
        self.mensajes = []

    def registro_usuario(self, username, bio = ""):
        if username in self.usuarios:
            print("Este usuario ya existe.")
        else:
            self.usuarios[username] = Usuario(username, bio)

    def crear_personaje(self, username, nombre, raza, clase, nivel, atributos = None):
        p = Personaje(nombre, raza, clase, nivel, atributos)
        self.usuarios[username].personajes.append(p)

    def publicar(self, username, contenido, personaje):
        pub = Publicacion(username, contenido, personaje)
        self.publicaciones.append(pub)

    def enviar_mensaje(self, remitente, destinatario, contenido):
        msg = Mensaje(remitente, destinatario, contenido)
        self.mensajes.append(msg)
