import math

def secant_method():

    function=input("Enter your function :")

    def f(x):
        f=eval(function)
        return f

    a=float(input("Enter the value of a :"))
    b=float(input("Enter the value of b :"))
    stop_c=10**-3
    iter=0

    while iter < 100:
        iter+=1

        if f(b)-f(a) == 0:
            print("Division by zero not possible")
            break

        p=b-(f(b)*(b-a))/(f(b)-f(a))

        if 0 <= f(p) <= stop_c:
            print("The root is :",p)
            break
        else:
            a=b
            b=p

    else:
        print("You have reached the maximum number of iterations")


def main():
    secant_method()

main()
