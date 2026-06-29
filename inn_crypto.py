import struct
import sys
import os

# Tabela S-Box fixa
S_BOX = [0xE, 0x4, 0xD, 0x1, 0x2, 0xF, 0xB, 0x8, 0x3, 0xA, 0x6, 0xC, 0x5, 0x9, 0x0, 0x7]
# Tabela Inversa para decriptação rápida
INV_S_BOX = [S_BOX.index(i) for i in range(16)]

# --- Funções do Algoritmo ---

def aplicar_sbox(bloco, box):
    resultado = 0
    for i in range(8):
        nibble = (bloco >> (i * 4)) & 0xF
        resultado |= (box[nibble] << (i * 4))
    return resultado

def aplicar_permutacao(bloco, reverter=False):
    if not reverter:
        return ((bloco << 7) & 0xFFFFFFFF) | (bloco >> 25)
    else:
        return ((bloco >> 7) & 0x01FFFFFF) | ((bloco << 25) & 0xFE000000)

def gerar_subchaves(chave, rodadas=3):
    subchaves = []
    for i in range(rodadas):
        subchave = ((chave << (i * 5)) | (chave >> (32 - (i * 5)))) ^ (i * 0x55555555)
        subchaves.append(subchave & 0xFFFFFFFF)
    return subchaves

def processar_bloco(bloco, chave, modo='enc'):
    subchaves = gerar_subchaves(chave)
    if modo == 'dec':
        subchaves = subchaves[::-1]
    
    for subchave in subchaves:
        if modo == 'enc':
            bloco ^= subchave
            bloco = aplicar_sbox(bloco, S_BOX)
            bloco = aplicar_permutacao(bloco)
        else:
            bloco = aplicar_permutacao(bloco, True)
            bloco = aplicar_sbox(bloco, INV_S_BOX)
            bloco ^= subchave
    return bloco

# --- Funções de Encriptação e Decriptação de Blocos ---
def executar(arquivo_in, arquivo_out, chave, modo):
    if modo == 'enc':
        with open(arquivo_in, 'rb') as f:
            data = f.read()
        pad_len = 4 - (len(data) % 4)
        data += bytes([pad_len] * pad_len)
    else:
        with open(arquivo_in, 'rb') as f:
            data = f.read()

    with open(arquivo_out, 'wb') as f:
        for i in range(0, len(data), 4):
            bloco = struct.unpack('>I', data[i:i+4])[0]
            resultado = processar_bloco(bloco, chave, modo)
            f.write(struct.pack('>I', resultado))
    
    if modo == 'dec':
        # Remove o padding ao final da decriptação
        with open(arquivo_out, 'rb+') as f:
            conteudo = f.read()
            pad_len = conteudo[-1]
            f.seek(0)
            f.write(conteudo[:-pad_len])
            f.truncate()

# --- Interface ---

if __name__ == "__main__":
    if len(sys.argv) < 5:
        print("Uso: python script.py <enc/dec> <chave_int> <in> <out>")
    else:
        modo, chave, fin, fout = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
        executar(fin, fout, chave, modo)
        print(f"Operação '{modo}' concluída com sucesso.")