class my_class:
    name="Mansi"
    sur="Sharma"
    def __init__(self):
        print("Hello")

    def info(self):
        print(f"name = {self.name} sur = {self.sur}")
        
    def __setattr__(self, name, value):
        pass

# c1=my_class()
# c1.info()
# c1.name="M"
# c1.sur="S"
# # c1.info()
# print(c1.name,c1.sur)


def greet(fx):
  def my_deco():
    print("Welocme!!")
    fx()
    print("ThANKS BYE")
  return my_deco

@greet
def hello():
  print("Mansi Sharma")

def mea():
  print("Good Morning")

# hello()
# greet(mea)()

def ghapla(fx):
  def mg(*args,**kwargs):
    print("Bakkk")
    fx(*args,**kwargs)
    print("byeeeeeeeeeeeeeeeeeee")
  return mg

@ghapla
def hello2(x,y):
  print("Mansi Sharma ji",x,y)

# hello2(9,10)

# ghapla(hello2)(9,10)


class getSet:
    classVar="CV"
    def __init__(self,name):
      self.name=name
      self.num=10
      self._name="Mansi"
      self._num=20
      self.__pri="l"
      getSet.classVar=name

    def getName(self):
      return self._name
    
    def getNum(self):
       return self._num
    
    def setName(self,name):
       self._name=name

    def setNum(self,num):
       self._num=num; 
    
    def allInfo(self):
       print(f"name={self.name} , num={self.num}, _name={self._name}, _num={self._num} , cv={getSet.classVar}")

obj1=getSet("Hell")  
obj1.allInfo();
obj1.set="Shiv"
obj1.allInfo()

obj2=getSet("hanji")
obj2.allInfo()
print(obj2._name)
      