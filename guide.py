"""Busca lexical de evidências sintéticas, sem LLM ou rede."""
import json
import re
import unicodedata
from pathlib import Path

CORPUS_PATH = Path(__file__).with_name("corpus.json")
INTENTS = {
    "horario": ("horario", "horarios", "quando abre", "que horas", "quando atende", "horas de atendimento"),
    "documentos": ("documento", "documentos", "o que levar", "preciso levar", "comprovante"),
    "inscricao": ("inscricao", "inscrever", "como agendar", "agendamento", "como me cadastro"),
}
# A baseline recusa perguntas que misturam horários com condições não documentadas.
OUTSIDE = ("amanha", "hoje", "feriado", "gratuito", "preco", "telefone", "endereco",
           "acessivel", "acessibilidade", "emergencia", "real", "data", "online", "site", "whatsapp",
           "domingo", "segunda", "terca", "quarta", "quinta", "sexta", "sabado",
           "fechado", "ate", "estacionamento", "menor", "crianca", "validade", "cpf", "rg")

def normalize(text):
    normalized = unicodedata.normalize("NFKD", text.casefold())
    return " ".join(re.findall("[a-z0-9]+", "".join(c for c in normalized if not unicodedata.combining(c))))

def has(text, phrase):
    return f" {normalize(phrase)} " in f" {text} "

def load_corpus():
    return json.loads(CORPUS_PATH.read_text(encoding="utf-8"))

def answer(question, corpus=None):
    def refuse(reason):
        return {"status": "recusa", "reason": reason, "answer": "Não encontrei evidência suficiente nesta base fictícia.", "citations": []}
    if not isinstance(question, str) or not question.strip() or len(question) > 300:
        return refuse("entrada_invalida")
    query = normalize(question)
    if any(has(query, p) for p in OUTSIDE):
        return refuse("fora_do_escopo")
    documents = [doc for doc in (load_corpus() if corpus is None else corpus)
                 if any(has(query, alias) for alias in doc["aliases"])]
    intents = [slot for slot, phrases in INTENTS.items() if any(has(query, p) for p in phrases)]
    if len(documents) != 1 or len(intents) != 1:
        return refuse("consulta_ambigua_ou_desconhecida")
    # Não responde perguntas compostas na mesma rodada.
    if re.search(r"\b(e|ou|tambem|alem)\b", query):
        return refuse("consulta_composta")
    doc, slot = documents[0], intents[0]
    evidence = doc["facts"].get(slot)
    if not evidence:
        return refuse("campo_sem_evidencia")
    return {"status": "respondida", "answer": evidence, "citations": [{"id": f"{doc['id']}#{slot}", "title": doc["title"], "evidence": evidence}]}
