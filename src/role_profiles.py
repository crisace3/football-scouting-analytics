"""Position- and role-specific scouting criteria.

Weights are relative importance percentages within each role and always sum to 100.
They are an observation framework, not universal performance truths.
"""

POSITIONS = {
    "POR": {"label": "Portero"},
    "DFC": {"label": "Defensa central"},
    "LD": {"label": "Lateral derecho"},
    "LI": {"label": "Lateral izquierdo"},
    "MCD": {"label": "Mediocentro defensivo"},
    "MC": {"label": "Centrocampista"},
    "MP": {"label": "Mediapunta"},
    "ED": {"label": "Extremo derecho"},
    "EI": {"label": "Extremo izquierdo"},
    "DC": {"label": "Delantero centro"},
}

ROLE_PROFILES = {
    "POR": {
        "Portero de área": {
            "description": "Perfil orientado a proteger la portería, dominar el área y resolver acciones de finalización.",
            "criteria": [
                ("Paradas y blocajes", "Capacidad para detener y asegurar remates; control de rechaces.", 25),
                ("Dominio del área", "Salidas por alto, centros laterales y protección del espacio próximo.", 20),
                ("Colocación y lectura", "Orientación corporal, ajuste de posición y anticipación de la trayectoria.", 20),
                ("Juego de pies", "Control, pase corto y medio bajo presión.", 15),
                ("Uno contra uno", "Temporización, reducción de ángulo y elección del momento de intervención.", 10),
                ("Comunicación", "Liderazgo, organización de la línea defensiva y claridad en las consignas.", 10),
            ],
        },
        "Portero adelantado": {
            "description": "Perfil que participa activamente en la defensa del espacio a la espalda y en la salida de balón.",
            "criteria": [
                ("Defensa de profundidad", "Lectura de balones a la espalda y decisión para salir del área.", 25),
                ("Juego de pies", "Calidad y variedad de pase para superar primeras líneas.", 25),
                ("Toma de decisiones", "Elección entre jugar corto, directo o asegurar la posesión.", 20),
                ("Anticipación", "Lectura de rupturas, pases filtrados y segundas jugadas.", 15),
                ("Uno contra uno", "Gestión de duelos lejos de la portería.", 10),
                ("Comunicación", "Coordinación de alturas y coberturas con la defensa.", 5),
            ],
        },
    },
    "DFC": {
        "Central corrector": {
            "description": "Central con capacidad para defender grandes espacios, corregir y proteger la profundidad.",
            "criteria": [
                ("Defensa de profundidad", "Control de la espalda, orientación y carrera hacia portería propia.", 25),
                ("Duelos defensivos", "Rendimiento en duelos terrestres y aéreos.", 20),
                ("Anticipación", "Lectura de trayectorias e intercepción de líneas de pase.", 20),
                ("Velocidad y agilidad", "Capacidad de reacción, giro y desplazamiento en campo abierto.", 15),
                ("Concentración", "Continuidad defensiva y reducción de errores no forzados.", 10),
                ("Salida de balón", "Primer pase seguro tras recuperación.", 10),
            ],
        },
        "Central constructor": {
            "description": "Central que aporta valor en inicio, progresión y superación de la primera presión.",
            "criteria": [
                ("Pase progresivo", "Capacidad para encontrar compañeros por delante de la línea de presión.", 25),
                ("Conducción", "Avance con balón para atraer rivales y liberar compañeros.", 15),
                ("Orientación corporal", "Recepción perfilada y preparación de la siguiente acción.", 15),
                ("Toma de decisiones", "Selección de riesgo, ritmo y tipo de pase.", 15),
                ("Duelos defensivos", "Fiabilidad en acciones de defensa directa.", 15),
                ("Defensa de área", "Marcaje, despeje y protección de zona central.", 15),
            ],
        },
        "Central dominante": {
            "description": "Central que destaca por imponerse en duelos y controlar el área propia.",
            "criteria": [
                ("Duelos aéreos", "Dominio del juego aéreo defensivo y ofensivo.", 25),
                ("Duelos terrestres", "Capacidad para imponerse en contactos y entradas.", 20),
                ("Defensa de área", "Marcaje, vigilancia y protección de zonas de remate.", 20),
                ("Agresividad defensiva", "Timing para saltar, temporizar y disputar.", 15),
                ("Concentración", "Atención a referencias, rechaces y segundas jugadas.", 10),
                ("Pase seguro", "Continuidad en la circulación tras recuperación.", 10),
            ],
        },
    },
    "LD": {},
    "LI": {},
    "MCD": {
        "Pivote posicional": {
            "description": "Mediocentro que da equilibrio, ofrece líneas de pase y protege el carril central.",
            "criteria": [
                ("Posicionamiento", "Ocupación de espacios de apoyo y protección por delante de centrales.", 25),
                ("Orientación y escaneo", "Información previa y recepción perfilada.", 15),
                ("Pase y continuidad", "Precisión y ritmo para sostener la circulación.", 20),
                ("Progresión", "Pases que superan líneas y conectan con jugadores interiores.", 15),
                ("Defensa preventiva", "Control de rivales, coberturas y protección de transiciones.", 15),
                ("Resistencia a presión", "Capacidad para conservar y decidir bajo acoso.", 10),
            ],
        },
        "Pivote recuperador": {
            "description": "Mediocentro con prioridad en recuperar, disputar y proteger el espacio central.",
            "criteria": [
                ("Lectura defensiva", "Detección de líneas de pase y anticipación.", 25),
                ("Duelos y entradas", "Capacidad para recuperar sin cometer faltas evitables.", 20),
                ("Coberturas", "Ayudas a laterales e interiores y protección de zona central.", 20),
                ("Transición tras robo", "Primera decisión y pase después de recuperar.", 15),
                ("Intensidad y recorrido", "Repetición de esfuerzos y capacidad de sostener el ritmo.", 10),
                ("Disciplina posicional", "Equilibrio y control de la estructura del equipo.", 10),
            ],
        },
        "Organizador de base": {
            "description": "Pivote que dirige el inicio y cambia el ritmo mediante la distribución.",
            "criteria": [
                ("Visión y escaneo", "Lectura de espacios libres y detección de ventajas.", 20),
                ("Pase progresivo", "Capacidad para superar líneas por dentro o cambiar orientación.", 25),
                ("Control orientado", "Preparación de la acción siguiente ante presión.", 15),
                ("Gestión del ritmo", "Elección entre acelerar, pausar y conservar.", 15),
                ("Resistencia a presión", "Soluciones ante presión individual y colectiva.", 15),
                ("Equilibrio defensivo", "Ubicación para proteger al equipo tras pérdida.", 10),
            ],
        },
    },
    "MC": {
        "Interior organizador": {
            "description": "Centrocampista que conecta alturas, ofrece apoyos y facilita la progresión.",
            "criteria": [
                ("Escaneo y orientación", "Información previa, perfil corporal y recepción.", 20),
                ("Pase entre líneas", "Capacidad para conectar con jugadores avanzados.", 20),
                ("Apoyos y movilidad", "Creación de líneas de pase y ocupación de intervalos.", 20),
                ("Conducción progresiva", "Superación de rivales y avance con balón.", 15),
                ("Presión tras pérdida", "Reacción inmediata y capacidad de recuperar.", 15),
                ("Llegada al área", "Acompañamiento y ocupación de zonas de remate.", 10),
            ],
        },
        "Interior llegador": {
            "description": "Centrocampista que ataca espacios, acompaña la jugada y amenaza el área.",
            "criteria": [
                ("Rupturas y desmarques", "Timing y elección de espacios a espalda de mediocampo.", 25),
                ("Llegada al área", "Ocupación de zonas de remate y segunda línea.", 20),
                ("Finalización", "Calidad de golpeo y selección de remate.", 15),
                ("Conducción", "Capacidad para ganar metros y romper líneas.", 15),
                ("Presión y recorrido", "Esfuerzo para presionar y repetir acciones.", 15),
                ("Asociación", "Paredes, apoyos y continuidad en espacios reducidos.", 10),
            ],
        },
        "Centrocampista box-to-box": {
            "description": "Perfil de recorrido e influencia en ambas áreas y en las transiciones.",
            "criteria": [
                ("Recorrido e intensidad", "Capacidad para repetir esfuerzos de área a área.", 20),
                ("Duelos", "Competitividad en disputas y segundas jugadas.", 15),
                ("Conducción progresiva", "Transporte para superar líneas.", 15),
                ("Pase y asociación", "Continuidad y conexión en diferentes alturas.", 15),
                ("Llegada al área", "Acompañamiento y amenaza ofensiva.", 15),
                ("Transición defensiva", "Reacción, retorno y protección del carril central.", 20),
            ],
        },
    },
    "MP": {
        "Mediapunta creador": {
            "description": "Jugador que recibe entre líneas y genera ventajas mediante pase, giro y asociación.",
            "criteria": [
                ("Recepción entre líneas", "Detección y ocupación de espacios a la espalda del medio rival.", 20),
                ("Visión y último pase", "Capacidad para asistir y filtrar pases decisivos.", 25),
                ("Giro y control", "Habilidad para orientarse y jugar hacia delante.", 15),
                ("Creatividad", "Generación de soluciones en espacios reducidos.", 15),
                ("Asociación", "Paredes, tercer hombre y conexiones con extremos y delantero.", 15),
                ("Presión", "Orientación y activación de la presión tras pérdida.", 10),
            ],
        },
        "Mediapunta llegador": {
            "description": "Mediapunta que prioriza atacar el área y aparecer en zonas de finalización.",
            "criteria": [
                ("Ataque de espacios", "Rupturas desde segunda línea y lectura de intervalos.", 20),
                ("Llegada y finalización", "Elección de zona, timing y calidad de remate.", 25),
                ("Movilidad", "Intercambios, apoyos y desmarques para desorganizar.", 15),
                ("Conducción", "Capacidad para atacar defensores y progresar.", 15),
                ("Asociación", "Combinación en último tercio.", 15),
                ("Presión", "Participación en la primera línea de presión.", 10),
            ],
        },
    },
    "ED": {},
    "EI": {},
    "DC": {
        "Delantero referencia": {
            "description": "Delantero que fija centrales, ofrece apoyos y da continuidad al juego directo.",
            "criteria": [
                ("Juego de espaldas", "Protección, descarga y continuidad bajo contacto.", 25),
                ("Duelos aéreos", "Capacidad para ganar y orientar disputas.", 20),
                ("Fijación", "Ocupación de centrales y generación de espacio para compañeros.", 15),
                ("Finalización", "Eficacia y variedad en zona de remate.", 20),
                ("Asociación", "Descargas, apoyos y juego de cara.", 10),
                ("Presión", "Orientación y activación de la presión sobre centrales.", 10),
            ],
        },
        "Delantero móvil": {
            "description": "Delantero que alterna apoyos y rupturas para atacar profundidad y desajustar marcas.",
            "criteria": [
                ("Desmarques de ruptura", "Timing, trayectoria y ataque de la espalda.", 25),
                ("Movilidad", "Cambios de altura y movimientos para liberar espacios.", 20),
                ("Finalización", "Calidad y variedad de remate.", 20),
                ("Ataque de profundidad", "Amenaza constante y lectura de última línea.", 15),
                ("Asociación", "Apoyos, paredes y combinaciones.", 10),
                ("Presión", "Trabajo sobre salida rival y reacción tras pérdida.", 10),
            ],
        },
        "Delantero presionante": {
            "description": "Delantero que lidera la presión, condiciona la salida rival y amenaza tras recuperación.",
            "criteria": [
                ("Orientación de presión", "Trayectorias que cierran líneas de pase y fuerzan un lado.", 25),
                ("Intensidad y repetición", "Capacidad para sostener esfuerzos de presión.", 20),
                ("Lectura de salida", "Identificación de disparadores y momentos para saltar.", 20),
                ("Profundidad", "Amenaza al espacio tras recuperación.", 15),
                ("Finalización", "Resolución de ocasiones en transición.", 10),
                ("Asociación", "Continuidad para conectar con el bloque.", 10),
            ],
        },
    },
}


def _with_defaults(position, role, profile):
    """Return a defensive copy and fill generic role families where needed."""
    return {
        "position": position,
        "role": role,
        "name": role,
        "description": profile["description"],
        "criteria": [
            {"criterion": name, "description": description, "weight": weight}
            for name, description, weight in profile["criteria"]
        ],
    }


def get_roles(position):
    if position not in POSITIONS:
        raise KeyError(f"Posición no reconocida: {position}")
    profiles = ROLE_PROFILES.get(position, {})
    if profiles:
        return list(profiles)
    if position in ("LD", "LI"):
        return ["Lateral profundo", "Lateral equilibrador", "Carrilero"]
    if position in ("ED", "EI"):
        return ["Extremo desequilibrante", "Extremo asociativo", "Extremo interior"]
    return ["Rol general"]


def get_role_profile(position, role):
    profiles = ROLE_PROFILES.get(position, {})
    if role in profiles:
        return _with_defaults(position, role, profiles[role])

    generic = {
        "Lateral profundo": (
            "Lateral que aporta amplitud, profundidad y presencia en último tercio.",
            [("Proyección y amplitud", "Capacidad para dar amplitud y llegar a zonas avanzadas.", 20),
             ("Centros y último pase", "Calidad de centro, pase atrás y elección final.", 20),
             ("Desdoblamientos", "Timing de subida y coordinación con el extremo.", 15),
             ("Duelos defensivos", "Defensa del uno contra uno y del segundo palo.", 15),
             ("Transición defensiva", "Retorno y control del espacio a la espalda.", 15),
             ("Resistencia", "Capacidad para repetir recorridos.", 15)],
        ),
        "Lateral equilibrador": (
            "Lateral que prioriza la seguridad, la estructura y el equilibrio del equipo.",
            [("Posicionamiento", "Altura y anchura adecuadas según la fase.", 25),
             ("Defensa del uno contra uno", "Control de distancia, orientación y temporización.", 20),
             ("Coberturas", "Ayudas al central y protección del segundo palo.", 20),
             ("Circulación", "Pase seguro y elección de cuándo progresar.", 15),
             ("Transición defensiva", "Reacción y protección del espacio exterior.", 10),
             ("Apoyo interior", "Capacidad para cerrar por dentro y ofrecer salida.", 10)],
        ),
        "Carrilero": (
            "Jugador de banda con responsabilidades amplias en profundidad y recorrido.",
            [("Profundidad", "Ataque de espacio y ocupación de carril exterior.", 20),
             ("Centros y último pase", "Producción desde zonas de banda.", 20),
             ("Duelos ofensivos", "Desborde y superación del rival.", 15),
             ("Duelos defensivos", "Defensa de banda y seguimiento de carreras.", 15),
             ("Resistencia", "Repetición de esfuerzos largos.", 15),
             ("Transiciones", "Reacción para atacar y defender tras cambio de posesión.", 15)],
        ),
        "Extremo desequilibrante": (
            "Extremo que busca superar rivales y generar ventajas en el uno contra uno.",
            [("Uno contra uno", "Desborde, cambios de ritmo y recursos técnicos.", 25),
             ("Conducción progresiva", "Capacidad para ganar metros y atraer ayudas.", 20),
             ("Creación de ocasiones", "Centros, pases atrás y asistencias potenciales.", 20),
             ("Amenaza de profundidad", "Rupturas y ataques a la espalda del lateral.", 15),
             ("Finalización", "Remate tras conducción o llegada al área.", 10),
             ("Trabajo defensivo", "Presión y ayudas al lateral propio.", 10)],
        ),
        "Extremo asociativo": (
            "Extremo que conecta con compañeros y progresa mediante combinaciones.",
            [("Asociación", "Paredes, tercer hombre y combinaciones interiores.", 25),
             ("Recepción y orientación", "Control perfilado y protección bajo presión.", 20),
             ("Pase decisivo", "Capacidad para crear ventajas mediante pase.", 20),
             ("Movilidad", "Apoyos interiores y cambios de altura.", 15),
             ("Conducción", "Progresión cuando dispone de espacio.", 10),
             ("Presión", "Coordinación defensiva con lateral y delantero.", 10)],
        ),
        "Extremo interior": (
            "Extremo que parte de banda y busca zonas interiores para finalizar o crear.",
            [("Diagonal interior", "Timing y lectura para atacar el intervalo.", 20),
             ("Finalización", "Calidad de remate desde carril interior.", 20),
             ("Conducción interior", "Capacidad para superar líneas hacia portería.", 20),
             ("Último pase", "Asistencia y pase filtrado desde zonas interiores.", 15),
             ("Juego asociativo", "Conexión con lateral, mediapunta y delantero.", 15),
             ("Presión tras pérdida", "Reacción para recuperar en zonas interiores.", 10)],
        ),
    }
    if role == "Rol general":
        generic_profile = ("Perfil general para observación inicial.", [
            ("Técnica", "Ejecución y control de acciones propias de la posición.", 20),
            ("Táctica", "Comprensión y ejecución de comportamientos del juego.", 20),
            ("Físico", "Capacidades físicas relevantes para competir.", 20),
            ("Toma de decisiones", "Selección de soluciones en diferentes contextos.", 20),
            ("Mentalidad competitiva", "Concentración, respuesta al error y continuidad.", 20),
        ])
    else:
        generic_profile = generic[role]
    description, criteria = generic_profile
    return _with_defaults(position, role, {"description": description, "criteria": criteria})
