import re,html,sys,json,urllib.request
from html.parser import HTMLParser
class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.out=[]; s.cur=None; s.buf=""; s.skip=0; s.in_nav=False
    def handle_starttag(s,tag,a):
        if tag in("script","style","nav","header","footer"): s.skip+=1
        if tag in("h1","h2","h3","h4","p","li") and not s.skip: s.cur=tag; s.buf=""
        if tag=="img" and not s.skip:
            d=dict(a)
            if d.get("src"): s.out.append(("img",d["src"],d.get("alt","")))
    def handle_endtag(s,tag):
        if tag in("script","style","nav","header","footer"): s.skip=max(0,s.skip-1)
        if tag==s.cur and not s.skip:
            t=" ".join(html.unescape(s.buf).split())
            if t: s.out.append((tag,t))
            s.cur=None
    def handle_data(s,d):
        if s.cur: s.buf+=d
def get(path):
    t=urllib.request.urlopen(urllib.request.Request("https://www.msquareclinic.com"+path,headers={"User-Agent":"Mozilla/5.0"}),timeout=30).read().decode("utf-8","ignore")
    p=P(); p.feed(t); return p.out,t
if __name__=="__main__":
    out,t=get(sys.argv[1])
    for x in out[:60]: print(x if x[0]!="img" else ("img",x[1][:60],x[2]))
    print(len(out))
