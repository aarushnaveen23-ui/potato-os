class FileContextService:
    def __init__(self,manager): self.manager=manager
    def make_excerpt(self,path):
        target=self.manager.resolve(path)
        return target.name,self.manager.read_text(target)
