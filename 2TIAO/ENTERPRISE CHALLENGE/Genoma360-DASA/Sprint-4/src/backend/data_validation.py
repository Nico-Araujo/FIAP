import math
from pydantic import BaseModel, ConfigDict, Field, model_validator
class Source(BaseModel):
    id:str=Field(min_length=1)
    titulo:str=Field(min_length=1)
    pagina:int=Field(gt=0)
    secao:str=Field(min_length=1)
class Result(Source):
    categoria:str=Field(min_length=1)
    classificacao:str=Field(min_length=1)
    texto_original:str=Field(min_length=10)
    explicacao_simplificada:str|None=None
class Characteristic(Source):
    descricao:str=Field(min_length=10)
class Ancestry(BaseModel):
    regiao:str=Field(min_length=1)
    percentual:float=Field(ge=0,le=100)
class Report(BaseModel):
    model_config=ConfigDict(extra='allow')
    dados_simulados:bool
    perfil:dict
    ancestralidade:list[Ancestry]=Field(min_length=1)
    resultados:list[Result]=Field(min_length=1)
    caracteristicas:list[Characteristic]
    @model_validator(mode='after')
    def check(self):
        if self.dados_simulados is not True: raise ValueError('A demonstração só aceita dados simulados')
        if not math.isclose(sum(a.percentual for a in self.ancestralidade),100,abs_tol=0.01): raise ValueError('Percentuais inválidos')
        ids=[x.id for x in self.resultados+self.caracteristicas]
        if len(ids)!=len(set(ids)) or 'ANC001' in ids: raise ValueError('IDs duplicados ou reservados')
        return self
def validar(dados):
    Report.model_validate(dados)
    return dados
