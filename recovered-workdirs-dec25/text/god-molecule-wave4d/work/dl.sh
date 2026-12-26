curl -sL --retry 5 -r 0-101117808 -o chunks/part00 "https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo/resolve/main/model.bin" &
curl -sL --retry 5 -r 101117809-202235617 -o chunks/part01 "https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo/resolve/main/model.bin" &
curl -sL --retry 5 -r 202235618-303353426 -o chunks/part02 "https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo/resolve/main/model.bin" &
curl -sL --retry 5 -r 303353427-404471235 -o chunks/part03 "https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo/resolve/main/model.bin" &
curl -sL --retry 5 -r 404471236-505589044 -o chunks/part04 "https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo/resolve/main/model.bin" &
curl -sL --retry 5 -r 505589045-606706853 -o chunks/part05 "https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo/resolve/main/model.bin" &
curl -sL --retry 5 -r 606706854-707824662 -o chunks/part06 "https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo/resolve/main/model.bin" &
curl -sL --retry 5 -r 707824663-808942471 -o chunks/part07 "https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo/resolve/main/model.bin" &
curl -sL --retry 5 -r 808942472-910060280 -o chunks/part08 "https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo/resolve/main/model.bin" &
curl -sL --retry 5 -r 910060281-1011178089 -o chunks/part09 "https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo/resolve/main/model.bin" &
curl -sL --retry 5 -r 1011178090-1112295898 -o chunks/part10 "https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo/resolve/main/model.bin" &
curl -sL --retry 5 -r 1112295899-1213413707 -o chunks/part11 "https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo/resolve/main/model.bin" &
curl -sL --retry 5 -r 1213413708-1314531516 -o chunks/part12 "https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo/resolve/main/model.bin" &
curl -sL --retry 5 -r 1314531517-1415649325 -o chunks/part13 "https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo/resolve/main/model.bin" &
curl -sL --retry 5 -r 1415649326-1516767134 -o chunks/part14 "https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo/resolve/main/model.bin" &
curl -sL --retry 5 -r 1516767135-1617884928 -o chunks/part15 "https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo/resolve/main/model.bin" &
wait
ls -lh chunks/
cat chunks/part* > models/turbo/model.bin
ls -lh models/turbo/model.bin
sha256sum models/turbo/model.bin
