C:.
|   .env
|   .gitignore
|   black_listed.txt
|   main.py
|   project_file_structure.md
|   README.md
|   requirements.txt
|   voice_message.ogg
|   voice_message.wav
|
| 
+---config
|   |   bot.conf
|   |   encryption_key.key
|   |   
|   \---messages
|           ar.json
|           de.json
|           en.json
|           es-mx.json
|           es.json
|           fa.json
|           fr-ch.json
|           fr.json
|           it.json
|           pt.json
|           ru.json
|           tr.json
|           ur.json
|           zh.json
|
+---data
|   |
|   +---knowledge_base_source
|   |   |   faq_en.json
|   |   |   faq_fa.json
|   |   |   persona_en.txt
|   |   |   persona_fa.txt
|   |
|   +---models
|   |   |   Meta-Llama-3-8B-Instruct.Q4_K_M.gguf
|   |
|   \---vector_db
|       | (ChromaDB files will be stored here)
|       |   chroma.sqlite3
|   
+---src
|   |   __init__.py
|   |
|   +---core
|   |   |   __init__.py
|   |   |   assistant.py
|   |   |   knowledge_base.py
|   |   |   language_manager.py
|   |   |   local_llm.py
|   |   |   utils.py
|   |
|   +---interfaces
|   |   |   __init__.py
|   |   |   telegram_interface.py
|   |
|   \--shared
|       |   __init__.py
|       |   app_logger.py
|       | 
|       \---logs
|           20250817-0001-bll.log
|           20250817-0001-msg.log
|           20250817-0001-sys.log
|
\---venv