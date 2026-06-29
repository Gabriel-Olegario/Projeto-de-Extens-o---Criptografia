import struct

from app import decriptar_bloco, encriptar_bloco

def processar_arquivo(caminho_entrada, caminho_saida, chave, modo='enc'):
    with open(caminho_entrada, 'rb') as fin, open(caminho_saida, 'wb') as fout:
        while True:
            bloco_bytes = fin.read(4)
            if not bloco_bytes:
                break
            
            # Ajuste de preenchimento se o arquivo for menor que 4 bytes
            if len(bloco_bytes) < 4:
                bloco_bytes = bloco_bytes.ljust(4, b'\0')
            
            bloco_int = struct.unpack('>I', bloco_bytes)[0]
            
            if modo == 'enc':
                resultado = encriptar_bloco(bloco_int, chave)
            else:
                resultado = decriptar_bloco(bloco_int, chave)
                
            fout.write(struct.pack('>I', resultado))

# Exemplo de uso:
# chave = 12345678
# processar_arquivo('documento.txt', 'documento.enc', chave, 'enc')