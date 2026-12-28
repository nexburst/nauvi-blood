# The tour, one function per scene: what is done and what is said. Read by tour.py. Places are points in a window of 1280x800.
# Every scene starts in an app of its own; what comes before the first say() is not filmed.

def s01_inicio():
    say("Vista general: primero, qué necesita atención en el clúster"); hold(2.5)
    go(330, 158); hold(1.2)
    say("⌘K lleva a todo: tipos, objetos, acciones y namespaces")
    palette("ns tienda", 0.8)
    palette("pods", 1.5)
def s02_tabla():
    to("ns tienda"); to("pods")
    say("La tabla se actualiza sola: estado, contenedores, CPU y memoria"); hold(1.5)
    key("/", "/", 0.3); text("web", 1.2)
    key("cmd+a", "", 0.1); key("backspace", "", 0.3); key("escape", "", 0.6)
    key("z", "Z", 1.5); key("z", "Z", 0.5)
    say("Clic derecho: todo lo que puedes hacer con el objeto")
    click(420, 164, 1.6, "right"); key("escape", "Esc", 0.4)
def s03_detalle():
    to("ns tienda"); to("pods")
    say("El detalle abre al lado, sin perder la tabla")
    click(330, 135, 1.8); wheel(1000, 500, -900, 1.5); wheel(1000, 500, 900, 0.8)
    say("YAML con colores, búsqueda y edición")
    click(979, 127, 1.5); wheel(1000, 500, -900, 1.5)
def s04_logs():
    to("ns tienda"); to("pods"); off("key j")
    say("Logs en vivo, en el panel de abajo")
    key("l", "L", 3)
    say("Filtra mientras siguen llegando")
    click(300, 460, 0.3); text("pago", 3)
def s05_terminal():
    to("ns tienda"); to("pods"); off("key /", "text web", "key enter", "key j")
    say("Una terminal dentro del contenedor, con S")
    key("s", "S", 1.8); text("nginx -v; hostname", 0.3); key("enter", "↩", 1)
    text("ls -l --color /", 0.3); key("enter", "↩", 1.2)
    text("curl -s localhost | head -5", 0.3); key("enter", "↩", 2)
def s06_escalar():
    to("ns tienda"); to("deployments"); off("key j", "key j", "key j", "key j")
    say("Escalar un Deployment, de 3 a 6")
    key("s", "S", 1); key("cmd+a", "", 0.2); text("6", 0.8); chime(); key("enter", "↩", 1.5)
    palette("pods", 3.5)
def s07_editar():
    to("ns tienda"); to("configmaps"); off("key j", "key e", "wait 1200")
    say("Editar YAML y ver el cambio exacto antes de aplicarlo"); hold(1)
    click(1010, 394, 0.6, "double"); text("debug", 1); click(1204, 163, 3)
def s08_puertos():
    to("ns tienda"); to("services")
    say("Port-forward desde el menú de un Service")
    click(400, 164, 0.8, "right"); click(450, 241, 1); key("tab", "", 0.3); text("19080", 0.8); chime(); key("enter", "↩", 1.5)
    palette("Port forwards", 2.5)
def s09_secretos():
    to("ns tienda"); to("secrets"); off("key /", "text base", "key enter", "key j")
    say("Los secretos salen tapados hasta que los pides")
    key("enter", "↩", 1.8)
    click(1083, 457, 2)
def s10_helm():
    to("ns tienda"); to("Helm releases")
    say("Helm: valores, manifiesto, historial y recursos de cada release")
    click(469, 138, 1.6)
    key("cmd+2", "⌘ 2", 1.4); key("cmd+3", "⌘ 3", 1.4); key("cmd+4", "⌘ 4", 2.5)
def s11_seguridad():
    to("ns tienda"); to("Image security", 2000)
    say("Seguridad de imágenes, con los reportes de Trivy del clúster"); hold(2)
    click(500, 203, 2.5)
def s12_resumen():
    to("Workloads overview")
    say("Cargas de trabajo, de un vistazo"); hold(2.2)
    say("Aplicaciones: todo lo que va junto, junto")
    palette("Applications", 1.5); click(500, 202, 2)
def s13_catalogo():
    say("El catálogo: todos tus clústeres en un lugar")
    click(377, 19, 2.5)
def s14_tema():
    say("Ajustes, y tema claro al momento")
    key("cmd+,", "⌘ ,", 1.2); click(1010, 202, 1.5)
    key("escape", "Esc", 1.5); palette("pods", 1.5); click(330, 135, 2.5)
