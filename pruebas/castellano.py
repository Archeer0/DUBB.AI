# Reescribe texto en castellano para que el modelo de voz pronuncie la z/c de España (θ) con "th" inglesa
# y no pronuncie la h muda. Uso: python castellano.py "texto"
import re, sys, unicodedata

def quitar_tilde(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")

def castellano(texto):
    def palabra(m):
        p = m.group(0)
        p = re.sub(r"(?i)(?<!c)h", "", p)  # h muda (se respeta "ch")
        p = re.sub(r"(?i)z|c(?=[eiéí])", "TH", p)
        p = re.sub(r"TH([eiéíaouáóú])", lambda v: "TH" + quitar_tilde(v.group(1)), p)
        p = re.sub(r"^TH", "thth", p, flags=re.I)  # a principio de palabra hace falta reforzarlo
        return p.replace("TH", "th")
    return re.sub(r"\w+", palabra, texto)

if __name__ == "__main__":
    print(castellano(sys.argv[1]))
