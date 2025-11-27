# a=input("Enter a:")
# b=input("Enter b:")

# if(a>b):
#     print("A>B",a,">",b)
# else:
#     print("No")  


# a=int(input("Enter Day:"))
# match a:
#     case 1:
#         print("M")
#     case 2:
#         print("T")
#     case _:
#         print("No")  


# for i in range(1,10,2):
#     print("i= ",i*2)

def add(a,b):
    return a+b

def sub(a,b):
    return a-b

# a=int(input("a:"))
# b=int(input("b:"))
# print(add(a,b),sub(a,b))

def len_v(*numbers):
  print(type(numbers))
  sum=0
  for i in numbers:
    sum=sum+i
  print(sum)

len_v(6,7,8,10)

# list
a=[1,2,3,4]
if(5 in a) :
   print("yes")
else :
   print("No")   

li=[1,2,3,5,6,6,87,9,4,3,1,1]
print(li[2:])
print(li[:])
print(li[::2])

li.sort()
print(li)

li.extend("Mansi")
li.append("Sharma")
print(li.pop())
li.extend([0,0])
print(li)

# tuple
tu=(1,2,3,4,5)
print(type(tu),tu,tu[::3])
lis=list(tu)
lis.append("hello")
tup=tuple(lis)
print(tup)

print(f"tuple is {tup} ans list is {lis}")

# sets

# set={1,2,3,4,5}
# set2={6,7,8,9}
# set.union(set2)
# print(set)
# set.update(set2)
# print(set)
# set.pop()
# set.remove(5)
# print(set)

ss={}
print(type(ss))
s=set()
print(type(s))

# dict
dic={
   "name":"mansi",
    "year":2,
    "sem":4,
    "friend":3
}

print(dic,dic.items(),dic.keys(),dic.values())
for key,val in dic.items():
   print(f"key = {key} val = {val}")

dict2={
    "learn":"web-dev",
    "learn2":"ml-python",
    "learn3":"java"
}

dic.update(dict2)
print(dic)

for i in range(5):
   print(i)
   if(i==3):
      break
else:
   print("Happy Ending")  
print("Only Ending")  

# try catch
# i=int(input("i="))
# j=int(input("j="))
# try:
#    print(i/j)
# except:
#    print("re")
# finally:
#    print("yes") 

# if(j==0):
#    raise ValueError("Enter correct !0")

l=[1,4,5,68,23,89,90,23]
for index,i in enumerate(l):
  print(f"index is {index} and i is {i}")
  if(index==6):
    print(f"index is {index} and top the class {i}")

n=["Mansi","Priyanka","Muskan","Riti","Shalini","Richa","Radhika","Palak","Vidhi","Poorva","Yamini"]
for index,i in enumerate(n):
  if(i=="Mansi" or i=="Riti" or i=="Vidhi"):
    print(f"index {index}={i} grp RVM")
  elif(i=="Priyanka" or i=="Muskan"):
    print(f"index {index}={i} grp PM")
  elif(i=="Poorva" or i=="Shalini"):
    print(f"index {index}={i} grp SP")
  else:
    print(f"index {index}={i} grp RPRY")

square=lambda x:x*x
lis=[1,2,3,4]
l=list(map(square,lis))  
print(l)  

filterE=lambda x:x>=3
l=list(filter(filterE,lis))
print(l)

from functools import reduce
print(reduce(lambda x,y:x+y,lis))

a=10
b=10
if(a is b):
    print("yes")
if(a==b):
   print("no")
