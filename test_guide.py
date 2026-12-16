import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen
from app import Handler
from guide import answer

class Contract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def test_ui(self):
        with urlopen(self.base, timeout=3) as response:
            self.assertIn("Dados 100% fictícios", response.read().decode())

    def test_grounded_http(self):
        q = urlencode({"q":"Quando abre a Oficina Ipê?"})
        with urlopen(f"{self.base}/api/pergunta?{q}",timeout=3) as response:
            data = json.load(response)
        self.assertEqual(data["citations"][0]["id"],"D02#horario")
        self.assertEqual(data["citations"][0]["evidence"],data["answer"])

    def test_refusal_http(self):
        q = urlencode({"q":"Qual o telefone da Biblioteca Aurora?"})
        with urlopen(f"{self.base}/api/pergunta?{q}",timeout=3) as response:
            data = json.load(response)
        self.assertEqual(data["status"],"recusa")
        self.assertEqual(data["citations"],[])

    def test_empty_or_repeated_query_400(self):
        for query in ("","?q=","?q=a&q=b"):
            with self.subTest(query=query), self.assertRaises(HTTPError) as e:
                urlopen(f"{self.base}/api/pergunta{query}",timeout=3)
            self.assertEqual(e.exception.code,400)
            e.exception.close()

    def test_missing_route_404(self):
        with self.assertRaises(HTTPError) as e:
            urlopen(f"{self.base}/nao-existe",timeout=3)
        self.assertEqual(e.exception.code,404)
        e.exception.close()

    def test_empty_corpus(self):
        self.assertEqual(answer("Qual o horário da biblioteca?",[])["status"], "recusa")

    def test_extra_scope(self):
        self.assertEqual(answer("Qual o horário real da biblioteca?")["reason"], "fora_do_escopo")
