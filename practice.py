# Type Casting
a="10"
b="Str"
print(a+b)

a=1.9
b=1
print(type(a+b))

a=100
b=2
print(a//b,a/b,type(a//b),type(a/b))

#user input
    # a=input("Enter name : ")
    # print("Hello-> ",a)

    # b=int(input("Enter num = "))
    # print(b,type(b))

# str
a='''
Today I am resharting my python learning
The very first start of internship at
SourceSoft Solutions pvt ltd
'''
print(a)

a="Mansi"
print(a[0],a[4])
for char in a:
    print(char)

# a='''
# Today I am resharting my python learning
# The very first start of internship at
# SourceSoft Solutions pvt ltd
# '''
# for char in a:
#     print(char)

print(a[1:3],a[::-1],a[0:5:2],a[:4],a[-4:5],len(a))

print(a.upper(),a.lower(),a.capitalize(),a.count('i'),a.center(1000))

s="!!!!xyz!!!"
print(s.rstrip("!"),s.lstrip("!"),s.strip("!"),s.replace("!","A"))

str="I am stay ping"
print(str.endswith("ng"),str.index("stay"),str.title())
