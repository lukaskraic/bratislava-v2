class_name Web
## Odľahčený profil pre prehliadač (WebGL 2): menej áut a ľudí, kratšie dohľadnosti, vlastná expozícia. Na počítači sa skúša prepínačom --web.
static var on := OS.has_feature("web") or OS.get_cmdline_user_args().has("--web")
static func ready() -> void: if OS.has_feature("web"): JavaScriptBridge.eval("window.hradReady && window.hradReady()")
