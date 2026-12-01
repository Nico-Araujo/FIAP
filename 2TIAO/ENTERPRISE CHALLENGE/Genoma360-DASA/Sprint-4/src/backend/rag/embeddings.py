import pickle
import unicodedata
from sklearn.feature_extraction.text import TfidfVectorizer
STOPWORDS='a as o os de da do das dos em no na nos nas um uma e ou se que com para por meu minha meus minhas seu sua seus suas este esta esse essa isso qual quais como quanto sobre relatorio resultado resultados perfil ficticio ficticia ficticios simulado simulada simulados genetico genetica diz informado consta descrito descreve tipo'.split()
ALIASES={'café':'cafeína','laticínios':'lactose lactase','origem':'ancestralidade','noturno':'cronotipo vespertino','noite':'cronotipo vespertino','comidas':'alimentos','movimentos rápidos':'fibras contração rápida','rende':'disposição'}
def normalizar(text):
    value=text.lower()
    for term,equivalent in ALIASES.items():
        if term in value: value+=' '+equivalent
    return ''.join(c for c in unicodedata.normalize('NFKD',value) if not unicodedata.combining(c))
class TfidfEmbeddingFunction:
    def __init__(self): self.vectorizer=TfidfVectorizer(preprocessor=normalizar,stop_words=STOPWORDS,ngram_range=(1,2))
    def fit(self,texts): self.vectorizer.fit(texts)
    def save(self,path): path.write_bytes(pickle.dumps(self.vectorizer))
    def load(self,path): self.vectorizer=pickle.loads(path.read_bytes())
    def __call__(self,texts): return self.vectorizer.transform(texts).toarray().tolist()
