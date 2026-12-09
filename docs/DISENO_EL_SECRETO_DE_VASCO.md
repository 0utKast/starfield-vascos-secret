# El secreto de Vasco (`ElSecretoDeVasco.esm`) — Diseño de Campaña y Guion del Acto I

> **Normas del proyecto:** Controles nativos de mando **Xbox** (`[A]`, `[B]`, `[X]`, `[Y]`, `[LB]`, `[RB]`, `[RT]`, `[Vista]`), progresión **100 % imperativa** (sin botones manuales de salto de paso), **100 % Permisos Abiertos** (sin dependencias externas ni clonación de voces reales) y voces en **español** (`eleven_v4`, sin signos `¡!` ni etiquetas teatrales).

---

## 1. Premisa Narrativa: La Directiva Encriptada de Vasco

Al completar tu primer encuentro con Constelación en La Logia (`MQ101` etapa `1800`, tras depositar el primer Artefacto en el pedestal y terminar la charla inicial con Sarah), **Vasco** detecta una subrutina oculta que permanecía latente en su memoria auxiliar desde antes de recogerte en Vectera.

- **El secreto:** Barrett y Walter Stroud grabaron una **Directiva Logística Clasificada en 3 Capas** en el núcleo de Vasco (*Protocolo Pionero*). Sabiendo que la búsqueda de los Artefactos obligaría a Constelación a operar en sistemas cada vez más remotos sin depender de suministros comprados en Nueva Atlántida ni del control de las Colonias Unidas, le ordenaron custodiar una red autónoma de **producción industrial, rutas de carga y comercio galáctico**.
- **Por qué la misión es imperativa por diseño:** Vasco no puede «contarte» las capas siguientes ni desbloquear sus archivos cifrados aunque quiera. Su protocolo solo descifra la clave siguiente cuando sus **sensores de campo verifican físicamente** en el mundo que la infraestructura exigida está construida, alimentada y en producción real.
- **Tono de Vasco:** Educado, metódico, literal y con humor involuntario propio de su personaje en `MQ101`.

---

## 2. Mapa de la Campaña (3 Capas de Cifrado / 3 Actos)

| Acto | Capa cifrada | Objetivo narrativo | Por qué es imposible sin construir la base | Recompensa (Opción A) |
| :--- | :--- | :--- | :--- | :--- |
| **Acto I** *(este lanzamiento)* | **Capa 01: «Nodo Alfa»** | Desbloquear el primer nodo de Constelación en **Jemison** con extracción autónoma de **Plomo (Pb)**, almacenamiento enlazado y puesto avanzado operativo con banco de fabricación propio. | Exige dominar de cero el ciclo completo de puesta en marcha: órbita, escaneo orbital `[LB]`, aterrizaje en suelo libre fuera de Nueva Atlántida, veta con escáner `[LB]`, baliza, extractor, energía solar, almacén sólido (incluyendo visita guiada al taller de La Logia y sus mesas de trabajo para fabricar **Marcos Dinámicos** si faltan), enlace de salida `[B] -> [RT] -> [A]` y módulo habitable con esclusa y banco industrial. | **Perk permanente `Protocolo de Vasco I`** (`+15 %` ritmo de extracción en puestos y `+25 kg` de capacidad de carga para transportar materiales) + **4.500 créditos** de fondo cifrado + **XP** + liberación de compañero exclusivo. |
| **Acto II** *(expansión planificada)* | **Capa 02: «La Línea de Suministro»** | Producir y exportar un lote industrial propio de **Marcos Dinámicos** para fabricar repetidores y balizas de largo alcance, cumpliendo el primer contrato logístico-comercial. | En Jemison no conviven Aluminio y Hierro en la misma veta inicial: obliga a levantar un puesto complementario en **Kurtz (`06090B`) / Zamka (`06090E`)**, enlazar un **Enlace de Carga intra-sistema** (`OnWorkshopCargoLinkChanged`), conectar energía al **Fabricador Simple** para fabricar los Marcos automáticamente y entregar el pedido al contacto comercial. | **Perk permanente `Protocolo de Vasco II`** (mejora de eficiencia logística/comercial y coste reducido en estructuras) + **9.000 créditos** + **XP**. |
| **Acto III** *(cierre planificado)* | **Capa 03: «Red Interestelar»** | Integrar el nodo fuera de Alpha Centauri con combustible **Helio-3**, personal asignado y defensa frente a piratas que interceptan la señal de tu ruta comercial. | Exige extracción de **Helio-3**, un **Enlace de Carga Inter-sistema**, **Estación de Tripulación** con personal asignado (`OnWorkshopNPCTransfer`) y defensa armada del puesto en combate real antes de abrir el archivo final con la verdad sobre la financiación secreta del proyecto. | **Perk permanente `Protocolo de Vasco III`** (maestría final de producción y comercio de Constelación) + alijo cifrado + epílogo completo con Vasco. |

---

## 3. Arquitectura Técnica del Acto I (Mecánicas Vanilla Verificadas)

### 3.1 Compatibilidad, activación y compañero único
- **Cero edición destructiva:** `ElSecretoDeVasco.esm` no edita ningún `NPC_` base ni ninguna celda de La Logia. Todo se gestiona mediante un `QuestReferenceAlias` sobre `Crew_Elite_Vasco` (`000057BB:Starfield.esm`).
- **Disparador oficial (`MQ101` `00003448`):**
  - La misión permanece latente y **no arranca durante Vectera/Kreet**. Se activa al comprobar `MQ101.GetStageDone(1800)` (justo al terminar la entrega del primer Artefacto en La Logia, cuando Vasco queda libre y reclutable mediante `CREW_EliteCrew_Vasco`). En partidas guardadas posteriores a `MQ101`, se activa en cuanto cargas partida (`OnPlayerLoadGame`).
- **Diálogo nativo + Transceptor (`0 kg`):**
  - Se añade una opción de diálogo propia dentro del menú normal de Vasco (`Category: PlayerDialogue` / `Topic` nativo) para iniciar y consultar el protocolo, sin bloquear sus opciones vanilla con `OnActivate`.
  - Al aceptar la misión, Vasco te entrega el **Transceptor de Constelación** (`0 kg`, `Inventario -> Ayuda`, usable desde Favoritos `[Y]` + Cruceta) para consultar en cualquier momento: *Qué hacer ahora*, *Materiales que llevas (+ bodega de la nave)* y *Recetas y ubicaciones de piezas*.
- **Bloqueo de compañero exclusivo (`COM_PQ_LockedIn`):**
  - Antes de reclutar y bloquear a Vasco, el script comprueba `COM_PQ_LockedInCompanion.GetValue() > -1`. Si en ese momento tienes otro compañero bloqueado por una misión principal (por ejemplo Sarah durante `MQ102`), Vasco te avisa de forma diegética de que debes concluir ese compromiso antes de iniciar la directiva cifrada, evitando conflictos de campaña.
  - Cuando no hay conflicto, el mod ejecuta `SQ_Crew.SetRoleActive(VascoRef)` y marca `COM_PQ_LockedIn = 1` en Vasco mientras dura el Acto I (`Stage 20..80`), liberándolo limpiamente en `Stage 100`.
  - Cualquier botón manual de «saltar paso» queda **eliminado**: el único avance entre etapas viene de acciones reales verificadas en el motor.

### 3.2 Máquina de estados imperativa del Acto I (`Stage 10 -> 100`)

| Etapa | Objetivo en HUD + Marcador azul | Condición exacta de avance (imperativa) | Filtros y red de seguridad |
| :--- | :--- | :--- | :--- |
| **`10`** | *Habla con Vasco en La Logia (Protocolo Encriptado)* → **Marcador en Vasco (`000057BB`)** | Elegir en el diálogo de Vasco iniciar la directiva encriptada (sin conflicto de `COM_PQ_LockedInCompanion`). | Activa compañero exclusivo Vasco (`COM_PQ_LockedIn = 1`), entrega **Transceptor (`0 kg`)** y avanza a `Stage 20`. |
| **`20`** | *Sube a tu nave y despega a la órbita de Jemison `[X]`* → **Marcador en `Alias_PlayerShip`** | `OnShipTakeOff(True)` o `OnLocationChange` entrando en `LocJemisonOrbit` (`01AB2C`) / `LocJemisonPlanet` (`01AB29`) con `IsInSpace() == True`. | Nunca avanza al salir de La Logia ni al caminar por Nueva Atlántida. |
| **`30`** | *Abre el Mapa Estelar en órbita y escanea Jemison `[LB]`* | `OnShipScan` sobre Jemison (`aPlanet.GetCurrentPlanet() == LocJemisonPlanet.GetCurrentPlanet()`). | Si el jugador ya llegó a órbita (`bReachedOrbit == True`) y Jemison ya estaba escaneado de antes, al completar un aterrizaje válido en Jemison avanza sin bloquearle. |
| **`35`** | *Elige una zona con Plomo (Pb) en Jemison y aterriza `[A] -> [X]`* | `OnShipLanding(True)` o `OnLocationChange` verificando `IsValidBuildableLandingOnJemison()`. | Exige: `!ship.IsInSpace()`, `!player.IsInSpace()`, `ship.IsLanded()`, planeta **Jemison**, `!IsSameLocation(CityNewAtlantisLocation 01295A)`, ausencia de `OutpostPreventPlacement` (`06902E`) y `LocTypeSettlement` (`022611`), y presencia de `LocTypeSurface` (`016503`). |
| **`40`** | *Sal de la nave, busca una veta de Plomo con el escáner `[LB]` y planta la Baliza `[X] -> [A]`* | `Actor.OnOutpostPlaced(akOutpostBeacon)`. | Al aterrizar (`Stage 40`) suena el diálogo de Vasco por comunicador pidiéndote salir; al cruzar fuera (`OnExitShipInterior`) Vasco baja junto a ti (apoyado por `SQ_PlayerShipScript.LoadVascoExterior()`). |
| **`50`** | *Coloca un Extractor de Plomo sobre la veta (Vista aérea `[Vista]`)* → **Marcador en `Alias_Outpost`** *(+ sub-marcadores si faltan piezas)* | `OnWorkshopObjectPlaced` con keyword `KwdHarvesters` (`008406`). | Comprueba `Jugador + Bodega Nave`: `5 Fe + 4 Al + 2 W`. Si falta algo, abre sub-misiones opcionales (`201` Amoli, `202` Wen, `204` Kurtz, `205` Zamka) y al completar materiales las cierra y apunta de vuelta a `Alias_Outpost`. |
| **`60`** | *Coloca un Panel Solar en Energía `[LB]/[RB]`* → **Marcador en `Alias_Outpost`** | `OnWorkshopObjectPlaced` (`KwdPower` `05A6DE`) o `OnOutpostItemPowerOn`. | Comprueba `4 Al + 3 Cu + 2 Be` + sub-marcadores de compra/minado si falta algo. |
| **`70`** | *Coloca un Almacén Sólido en Almacenamiento `[LB]/[RB]`* → **Marcador en `Alias_Outpost`** | `OnWorkshopObjectPlaced` sobre contenedores sólidos reales (`23AED9/A/B`) o detección en puesto. | Comprueba `3 Marcos Dinámicos + 6 Fe + 5 Al`. Si faltan Marcos, oculta el marcador del puesto, fija `203` **Taller de La Logia (`110FB4`, persistente)** como principal y deja `201/202/204/205`. Al bajar al sótano de La Logia explica las mesas y al regresar al puesto detalla los tipos y ubicación del almacén. |
| **`75`** | *Crea un Enlace de Salida desde el Extractor al Almacén `[B] -> [RT] -> [A]`* → **Marcador en `Alias_Outpost`** | `OnWorkshopOutputLink`. | Muestra aviso contextual en HUD dentro del modo construcción. |
| **`80`** | *Coloca Esclusa + Módulo Hab y dentro un Banco Industrial* → **Marcador en `Alias_Outpost`** | `OnWorkshopObjectPlaced` con estructura/esclusa (`OutpostGroupPackinDummy` `015804` / `OutpostSwitchAirlock*` `1B1861/4` / `SBOutpost_*`) **y** banco (`AnimFurnWorkbench` `01A21C` / `WorkbenchIndustrial` `1F50AD`). | Comprueba `15 Al + 8 Pb + 7 Sellador + 3 Fe` (el Plomo ya lo produce tu extractor). Si ya los colocaste antes en este puesto, salta directo a `100`. |
| **`100`** | *Capa 01 descifrada: Nodo Alfa operativo* | Automático al completar `Stage 80`. | Concede **Perk `Protocolo de Vasco I`**, **4.500 créditos**, **XP**, libera `COM_PQ_LockedIn` y deja a Vasco disponible con adelanto de la Capa 02. |

---

## 4. Borrador de Guion Completo — Acto I (ES, `eleven_v4`)

> Todas las líneas están escritas en español natural de España, **sin signos `¡!` ni etiquetas teatrales**, listas para audición y posterior síntesis uniforme.

### 4.1 Inicio en La Logia (`Stage 10 -> 20`)
- **Vasco (`vasco_01a/b/c_intro`, ~26 s en 3 tramos):**
  > «Capitán. Al completar la entrega del artefacto en La Logia se ha desbloqueado una directiva encriptada en mi núcleo de memoria. Barrett y Walter Stroud la programaron como Protocolo Pionero: organizar una red autónoma de producción y comercio galáctico para Constelación.»
  > «Para descifrar el primer nivel de archivos debemos levantar un puesto avanzado operativo en Jemison.»
  > «Si está de acuerdo, quedaré asignado como su único acompañante técnico hasta certificar la base. También añado mi transceptor de enlace a su inventario en Ayuda.»
- **Vasco — Aviso si hay otro compañero bloqueado por misión principal (`vasco_01b_bloqueo_otro`):**
  > «Detecto que otro miembro de la tripulación tiene asignada una directiva prioritaria en curso. Por seguridad operativa no puedo asumir el enlace exclusivo hasta que concluya ese encargo con su acompañante actual.»
- **Jugador H/M (`player_01_acepta`):**
  > «Una directiva secreta de producción y comercio. No suena nada mal, Vasco. Dime qué pasos hay que seguir y empecemos.»
- **Vasco (`vasco_02_despegar`):**
  > «Muy bien, Capitán. Sus archivos permanecerán cifrados hasta que mis sensores verifiquen cada fase sobre el terreno. Primer paso: suba a nuestra nave en el espaciopuerto y despegue hacia la órbita de Jemison.»

### 4.2 Órbita, Escaneo y Aterrizaje (`Stage 20 -> 30 -> 35 -> 40`)
- **Vasco (`vasco_03_orbita` — al entrar en órbita de Jemison):**
  > «Órbita de Jemison alcanzada. Abra el mapa estelar y pulse L B para realizar un escaneo orbital de recursos. Desde la ciudad a pie el juego no muestra los depósitos minerales, de modo que este paso es obligatorio antes de elegir zona de aterrizaje.»
- **Vasco (`vasco_04_escaneado` — tras `OnShipScan` en Jemison):**
  > «Escaneo orbital completado. Verá franjas coloreadas de plomo, cloro y agua sobre la superficie. Para nuestro primer nodo industrial el plomo es el recurso más práctico. Seleccione con A una zona de plomo fuera de Nueva Atlántida y pulse X para aterrizar.»
- **Jugador H/M (`player_02_aterrizaje` — al tocar suelo fuera de ciudad):**
  > «Ya hemos tocado tierra. Qué hacemos ahora, Vasco.»
- **Vasco (`vasco_05_aterrizado` — al aterrizar fuera de Nueva Atlántida, aún en cabina):**
  > «Aterrizaje confirmado fuera del perímetro urbano. Ahora salga de la nave, aléjese de la zona de descarga y active su escáner manual con L B. Busque una veta brillante de plomo en el suelo, pulse X para desplegar la baliza y A para fundar el puesto.»

### 4.3 Extractor, Energía, Almacén (Marcos), Enlace y Refugio (`Stage 50 -> 100`)
- **Jugador H/M (`player_03_falta_ext`):**
  > «Vasco, el sistema me indica que faltan materiales para el extractor de plomo. Dónde podemos conseguirlos.»
- **Vasco (`vasco_06_falta_ext`):**
  > «Un extractor de plomo requiere cinco de hierro, cuatro de aluminio y dos de tungsteno. He marcado en su mapa a Amoli en Jemison Mercantile y a Wen en U C Distribution, además de las lunas Kurtz y Zamka por si prefiere extraerlos manualmente.»
- **Vasco (`vasco_07_extractor`):**
  > «Baliza operativa y materiales verificados en inventario o bodega. Entre en el menú de construcción, seleccione la pestaña Extractores con L B o R B y coloque un extractor de plomo sobre la veta con A. Puede pulsar Vista para pasar a cámara aérea.»
- **Vasco (`vasco_08_falta_pow`):**
  > «El extractor está colocado, aunque sin flujo eléctrico su rendimiento actual es exactamente cero. Para construir un panel solar necesita cuatro de aluminio, tres de cobre y dos de berilio. Le dejo marcados los puntos de suministro.»
- **Vasco (`vasco_09_energia`):**
  > «Extractor listo. Cambie ahora a la pestaña Energía y coloque un panel solar con A. No requiere cableado adicional: el generador alimenta automáticamente todo el perímetro del puesto.»
- **Vasco (`vasco_10_almacen_ok` + `vasco_10b_almacen_tipos` + `vasco_10c_almacen_ubicacion`):**
  > «Suministro eléctrico estable y materiales verificados. Siguiente fase: instalar un almacén de sólidos para recoger el plomo que genera el extractor.»
  > «En Starfield existen cuatro tipos de almacenes según el estado del recurso: sólido para minerales como plomo, hierro o aluminio; líquido para agua; gas para helio o argón; y almacén de mercancías para piezas fabricadas como los marcos dinámicos.»
  > «El extractor se detiene en cuanto se llena su depósito interno, pero conectado a un almacén seguirá extrayendo sin parar. Abra el menú de construcción, vaya a Almacenamiento con L B o R B y sitúe un almacén sólido en terreno llano, cerca del extractor o de la zona de aterrizaje, para conectarlo fácilmente y recoger material cómodo.»
- **Jugador H/M (`player_04_falta_marcos`):**
  > «Me faltan marcos dinámicos para montar el almacén sólido. Cuál es la forma más rápida de obtenerlos.»
- **Vasco (`vasco_11_falta_marcos`):**
  > «Necesita tres marcos dinámicos, seis de hierro y cinco de aluminio. He marcado en su mapa a Amoli en Jemison Mercantile y a Wen en U C Distribution por si prefiere comprarlos, aunque le recomiendo bajar al taller en el sótano de La Logia para fabricarlos usted mismo y repasar las mesas de trabajo.»
- **Vasco al entrar en el taller de La Logia (`vasco_11b/c/d`):**
  > «Bienvenido al taller de Constelación, Capitán. Todas estas mesas utilizan automáticamente tanto los recursos de su inventario como los de la bodega de la nave. Aquí tiene banco de armas, banco de trajes espaciales, laboratorio farmacéutico, cocina y estación de investigación para desbloquear nuevos proyectos.»
  > «Para fabricar piezas de puestos avanzados usamos la mesa de trabajo industrial, situada junto a la pared detrás de la estación de investigación. Acérquese a ella y pulse A para abrir el panel de fabricación.»
  > «Dentro de la mesa industrial, seleccione Marco Dinámico. Cada unidad cuesta uno de hierro y uno de aluminio. Fabrique tres unidades con A; en cuanto las tenga, mis sensores volverán a marcar su puesto en Jemison.»
- **Vasco (`vasco_12_mats_ok` -> al volver al puesto en Stage 70: `vasco_12b_almacen_regreso` + `vasco_10b` + `vasco_10c`):**
  > «Recuento completo. Ya dispone de todos los materiales necesarios entre su inventario y la bodega de la nave. Cuando desee continuar, regrese a la baliza del puesto.»
  > «De vuelta en el puesto, Capitán. Ahora que ya dispone de los tres marcos dinámicos, el hierro y el aluminio, podemos construir el almacén de sólidos para guardar el plomo.» (+ explicación de los 4 tipos de almacén y dónde situarlo)
- **Vasco (`vasco_13_enlace`):**
  > «Almacén sólido operativo. Ahora ejecutaremos el paso que con mayor frecuencia provoca fallos de producción. Pulse B en toque corto para entrar en modo Modificar, apunte al extractor, pulse R T para crear enlace de salida y confirme con A sobre el almacén sólido.»
- **Vasco (`vasco_14_refugio`):**
  > «Flujo de enlace confirmado. El nodo ya extrae y almacena plomo de forma autónoma. Última verificación de la Capa Uno: en Estructuras coloque una esclusa y acople un módulo habitable pequeño, e instale en su interior un banco industrial desde la pestaña Fabricación.»
- **Jugador H/M (`player_05_completado`):**
  > «Base montada, extrayendo y con banco propio. Qué ha desbloqueado exactamente esa directiva tuya, Vasco.»
- **Vasco (`vasco_15a/b_completado`):**
  > «Sensores satisfechos, Capitán. La Capa Uno del Protocolo Pionero ha quedado descifrada. Transfiero el fondo cifrado de cuatro mil quinientos créditos y el registro de optimización logística a su perfil operativo.»
  > «El puesto ya produce su propio plomo, pero la Capa Dos le enseñará a viajar a otras lunas, conectar puestos mediante enlaces de carga y fabricar marcos dinámicos automáticamente. Quedo relevado del enlace exclusivo, pero sigo a su disposición: hable conmigo o use el transceptor cuando quiera iniciar la Capa Dos.»

---

## 5. Acto II — Capa 02: «La Línea de Suministro» (`ElSecretoDeVasco_Act2Quest` `000821`)

- **Inicio 100 % voluntario (sin requisitos de nivel ni viajes previos):** Tras completar el Acto I (`Stage 100`), Vasco ofrece en cualquier momento su menú de puente (`MsgAct2OfferMenu`) al hablar con él o desde el **Transceptor de Constelación** (`MsgAct2TransceiverReady`).
- **Máquina de estados (`Stage 20 -> 120`):**

| Etapa | Objetivo | Condición verificada en motor |
| :--- | :--- | :--- |
| **`20`** | Viajar en el Mapa Estelar a la órbita de **Kurtz** (`06090D`, luna de Jemison) | `IsInLocation(LocKurtzOrbit/LocKurtz)` en espacio |
| **`30`** | Escanear Kurtz `[LB]` y aterrizar en **Aluminio (Al)** `[A -> X]` | Aterrizaje confirmado en `LocKurtzSurface` (`06090C`) |
| **`40`** | Plantar Baliza en veta de Aluminio `[LB]` + `[X -> A]` | `Actor.OnOutpostPlaced` en Kurtz → `Alias_KurtzOutpost` |
| **`50`** | Montar Extractor Al + Panel Solar + Almacén Sólido enlazado en Kurtz | Almacén sólido (`23AED9/A/B`) + `OnWorkshopOutputLink` |
| **`60`** | Construir Enlace de Carga intra-sistema (`21919F`) y enlazar Almacén → caja **Saliente** (`219171`) | Enlace de carga presente + `OnWorkshopOutputLink` |
| **`70`** | Viajar a **Zamka** (`06090E`, luna de Olivas), escanear `[LB]` y aterrizar en **Hierro (Fe)** | Aterrizaje confirmado en `LocZamkaSurface` (`06090F`) |
| **`80`** | Plantar Baliza en veta de Hierro en Zamka `[X -> A]` | `Actor.OnOutpostPlaced` en Zamka → `Alias_ZamkaOutpost` |
| **`90`** | Montar Extractor Fe + Energía + Almacén Sólido enlazado + 2º Enlace de Carga en Zamka | `IsCargoLinkRef` colocado en `Alias_ZamkaOutpost` |
| **`100`** | Abrir consola del Enlace de Carga en Zamka `[A]` y emparejar ruta con Kurtz | `SQ_OutpostCargoLinkScript.SQ_OutpostCargoLinkChanged` (`akNewTarget != None`) |
| **`110`** | Construir Fabricador Simple (`27319F`) + Almacén de Mercancías (`29B453`/`1E741E`/`1E741D`) y enlazar Fe + Al → Fabricador → Mercancías | Ambos construidos + enlace al Almacén de Mercancías (o `>= 2` enlaces) |
| **`115 -> 120`** | Esperar/revisar producción automática del primer **Marco Dinámico** | `GetItemCount(246B6A) >= 1` en Almacén de Mercancías o Fabricador → **+9.000 cr**, **1.000 XP**, **`Protocolo de Vasco II`** (`+15 %` extracción en Kurtz/Zamka, `+25 kg` carga) |

---

## 6. Acto III — Capa 03: «Red Interestelar» (`ElSecretoDeVasco_Act3Quest` `000825`, `v0.9.0`)

- **Inicio voluntario tras completar el Acto II (`Stage 120`):** Al hablar con Vasco o abrir el Transceptor de Constelación (`MsgAct3TransceiverReady` `000D01`), puedes iniciar la **Capa 03: Red Interestelar**.
- **Progresión fluida desde nivel 1:** Solo exige **`Ingeniería de puestos` Rango 2** (`PlayerSkills` etapa `1001`: 1 punto + su desafío natural de 5 módulos) para investigar **`Defensa de los puestos 1`** (`00389F0D`), mientras Vasco explica en su guía el papel de **`Gestión de puestos`** (`0023826F`) y **`Asentamiento planetario`** (`0027CBC2`) sin forzar 9 puntos en Social.
- **Máquina de estados secuencial (`Stage 20 -> 120`):**

| Etapa | Objetivo | Condición verificada en motor |
| :--- | :--- | :--- |
| **`20`** | Saltar a **Narion** → órbita de **Andraphon** (`01B1B3`) | `IsInLocation(LocAndraphonOrbit/LocAndraphon)` en espacio |
| **`30`** | Escanear Andraphon `[LB]` y aterrizar en **Helio-3 (He-3)** (zona verde) | `IsInLocation(LocAndraphonSurface)` en suelo |
| **`40`** | Buscar veta de He-3 `[LB]` y plantar baliza (`[X] -> [A]`) | `Actor.OnOutpostPlaced` → `Alias_AndraphonOutpost` |
| **`50`** | Paso 1: Colocar **Extractor: helio-3** (`5 Al, 4 Ni, 3 Cu`) | `HasHe3ExtractorAtOutpost` (sin contar baliza) |
| **`55`** | Paso 2: Energía (`>= 5`) + **Almacenamiento de gas** (`3 Marcos, 6 Cu, 5 W`) + enlace Extractor → Almacenamiento | `bHasGasStorage && bLinkedHe3ToGas` + vigilancia `IsPowered()` |
| **`60`** | Paso 3: Colocar **Enlace de cargamento: intersistema** en Andraphon (`20 Fe, 12 Al, 1 Repetidor com., 3 Medidores de reacción`) | `HasInterSystemCargoLinkAtOutpost` |
| **`65`** | Paso 4: Enlazar **Almacenamiento de gas (He-3)** → depósito lateral de combustible de la plataforma | `OnWorkshopOutputLink` o ruta ya emparejada |
| **`70`** | Paso 5: Colocar 2º Enlace intersistema en **Zamka** (Alfa Centauri) y vincular **Zamka ↔ Andraphon** (con comprobación de materiales) | `SQ_OutpostCargoLinkChanged` o `OutpostCargoLinkMarkerScript.isLinked` |
| **`80`** | Paso 6: Volver a Andraphon y construir **Puesto de tripulación** (`5 Al, 2 Fe, 3 Ni`, pestaña **Varios**) | `HasCrewStationAtOutpost` / `AVSpaceshipCrewSlots >= 1` |
| **`85`** | Paso 7: Asignar `>= 1` tripulante a Andraphon (`[Menú] -> Nave -> [Y]`) *(si solo llevas a Vasco, abre automáticamente la subrama **`Tripulación de Vasco: Reclutamiento` `000826`**)* | `SQCrew.GetCrewAssignedToOutpost(andRef).Length >= 1` *(subrama `000826` completa: Fase 10 recluta 1–2 → Fase 20 asigna a Andraphon/nave → **+1.500 cr**, **+250 EXP**)* |
| **`90`** | Paso 8: `Ingeniería de puestos` Rango 2 (`PlayerSkills 1001`) + investigar **`Defensa de los puestos 1`** (`00389F0D`) | `Game.IsResearchComplete(00389F0D)` (con subrama autónoma de materiales `Obj 23`) |
| **`95`** | Paso 9: Construir **2 Torretas Mk I con energía** + **1 Minibot de seguridad** en Andraphon | `CountTurretsAtOutpost(andRef, True) >= 2 && HasSecurityMiniBotAtOutpost` |
| **`100`** | **Incursión Flota Carmesí** (solo tras salir de Workshop): 3 piratas nivelados atacan el perímetro | `OnDeath` + `TimerRaidPoll` hasta eliminar a los 3 atacantes |
| **`110 -> 120`** | Epílogo y descifrado final del archivo de Barrett y Walter Stroud | **`Protocolo de Vasco III`** (`+15 %` extracción Andraphon, `+25 kg` carga), **+18.000 cr**, **+2.000 XP**, nota **`Archivo Descifrado: Legado de Constelación`** (`000D30`) y liberación de Vasco |

---

## 7. Checklist y Estado Actual
- Acto I (`000820`): completo y verificado (`v0.2.4`–`v0.5.0`).
- Acto II (`000821`) + Investigación (`000823`) + Suministros (`000822`) + Academia Pionero (`000824`): completos y verificados en vivo (`v0.8.6`).
- Acto III (`000825`): integrado completo en `v0.9.0` con 22 locuciones ES nuevas (`000E50..000E63`), nota permanente `000D30`, detección energética en tiempo real e incursión de la Flota Carmesí.
