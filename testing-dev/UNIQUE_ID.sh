UNIQUE_ID=$(uuidgen)
TMP_DIR="/dev/shm/ownFont_temp/$UNIQUE_ID"
mkdir -p "$TMP_DIR"

python3 pbm_alinea.py -i upload/scan1.png -r templates/Plantilla_Ascii_01.png -o "$TMP_DIR"