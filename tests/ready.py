# The engine opens its storage first. Every goto and reload in the tests waits until it has started.
from playwright.sync_api import Page
READY="()=>typeof vault==='undefined'||document.documentElement.dataset.ready==='1'"
def after(f):
    def g(self,*a,**k):
        x=f(self,*a,**k);self.wait_for_function(READY);return x
    return g
raw_goto=Page.goto
Page.goto=after(Page.goto);Page.reload=after(Page.reload)
