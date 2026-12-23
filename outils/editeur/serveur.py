"""Serveur local de l'éditeur : sert la page et range les plans dans dispositions/ (MI20) et dispositions_z58000/.
Arguments : z58000 ouvre ce train, --sans-navigateur n'ouvre rien. Accessible depuis cette machine seulement."""
import json, re, sys, webbrowser, pathlib, urllib.parse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
ICI=pathlib.Path(__file__).resolve().parent; PORT=8747
PLANS={'/api/plans':ICI/'dispositions','/api/z58000/plans':ICI/'dispositions_z58000'}
HOTES={f'localhost:{PORT}',f'127.0.0.1:{PORT}'}
RESERVES={'con','prn','aux','nul',*(f'{a}{i}' for a in ('com','lpt') for i in range(1,10))}
def nom_ok(n): return bool(re.fullmatch(r"[\w\-][\w\- ']{0,58}[\w\-]|[\w\-]",n)) and n.lower() not in RESERVES
class H(BaseHTTPRequestHandler):
    def rep(self,code,corps,type_='application/json; charset=utf-8'):
        if not isinstance(corps,bytes): corps=json.dumps(corps,ensure_ascii=False).encode('utf-8')
        self.send_response(code); self.send_header('Content-Type',type_); self.send_header('Content-Length',str(len(corps))); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(corps)
    def permis(self):
        o=self.headers.get('Origin')
        if self.headers.get('Host') in HOTES and (o is None or o.removeprefix('http://') in HOTES): return True
        self.rep(403,{'erreur':'Accès refusé'}); return False
    def plan(self):
        base,_,n=self.path.rpartition('/'); n=urllib.parse.unquote(n)
        if nom_ok(n): return PLANS[base]/f'{n}.json'
        self.rep(400,{'erreur':"Nom refusé : lettres, chiffres, espaces et tirets, 60 caractères au plus."})
    def do_GET(self):
        if not self.permis(): return
        if self.path.split('?')[0]=='/': return self.rep(200,(ICI/'editeur.html').read_bytes(),'text/html; charset=utf-8')
        if self.path in ('/initial.json','/initial_z58000.json'): return self.rep(200,(ICI/self.path[1:]).read_bytes())
        if self.path in PLANS: return self.rep(200,[f.stem for f in sorted(PLANS[self.path].glob('*.json'),key=lambda f:-f.stat().st_mtime)])
        if self.path.rpartition('/')[0] in PLANS:
            f=self.plan()
            if f: self.rep(200,f.read_bytes()) if f.exists() else self.rep(404,{'erreur':'Plan introuvable'})
            return
        self.rep(404,{'erreur':'Introuvable'})
    def do_POST(self):
        if not self.permis(): return
        if self.path.rpartition('/')[0] not in PLANS: return self.rep(404,{'erreur':'Introuvable'})
        f=self.plan()
        if not f: return
        n=int(self.headers.get('Content-Length') or 0)
        if n>5_000_000: return self.rep(413,{'erreur':'Plan trop lourd'})
        try: D=json.loads(self.rfile.read(n)); assert isinstance(D.get('voitures'),dict)
        except Exception: return self.rep(400,{'erreur':'Plan illisible'})
        f.parent.mkdir(exist_ok=True); t=f.with_suffix('.tmp'); t.write_text(json.dumps(D,ensure_ascii=False,indent=1),encoding='utf-8'); t.replace(f)
        self.rep(200,{'fichier':f'MI20/outils/editeur/{f.parent.name}/{f.name}'})
    def log_message(self,*a): pass
class Serveur(ThreadingHTTPServer): allow_reuse_address=False      # sinon Windows laisse deux serveurs prendre le même port
if __name__=='__main__':
    url=f'http://localhost:{PORT}/'+('?train=z58000' if 'z58000' in sys.argv else '')
    try: s=Serveur(('127.0.0.1',PORT),H)
    except OSError:
        print("L'éditeur tourne déjà :",url)
        if '--sans-navigateur' not in sys.argv: webbrowser.open(url)
        sys.exit()
    print('Éditeur d\'aménagement :',url,'(fermer cette fenêtre pour arrêter)',flush=True)
    if '--sans-navigateur' not in sys.argv: webbrowser.open(url)
    try: s.serve_forever()
    except KeyboardInterrupt: pass
