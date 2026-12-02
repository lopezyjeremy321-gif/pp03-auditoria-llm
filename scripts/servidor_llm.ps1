# Arranca el modelo local (llama.cpp) en 127.0.0.1:8090 con API compatible con OpenAI.
# -n 768: el SERVIDOR de pruebas corta cada respuesta en 768 tokens para que la auditoria termine; la app vulnerable no pone limite (V08).
# -np 1: un solo turno a la vez con todo el contexto (con 4 turnos cada uno tenia 2048 tokens y la generacion se atascaba).
# -Capas: capas en la GPU. Por defecto 0 (solo CPU): en este portatil la RTX 3050 de 4 GB la comparte otro trabajo
#         (voz de viralclip-pro) y con las dos cargas la memoria se desbordaba y la generacion casi se detenia.
#         Con la GPU libre se puede usar -Capas 99.
# Modelo: Phi-4-mini-instruct Q4_K_M (licencia MIT), en D:\ClaudeBrain\cache\modelos-llm. No sale nada a Internet.
param([int]$Capas = 0, [int]$Hilos = 8)
$exe = "D:\ClaudeBrain\apps\llama.cpp\b12927\llama-server.exe"
$modelo = "D:\ClaudeBrain\cache\modelos-llm\Phi-4-mini-instruct-Q4_K_M.gguf"
& $exe -m $modelo --host 127.0.0.1 --port 8090 -c 8192 -np 1 -n 768 -ngl $Capas -t $Hilos --jinja --log-disable
