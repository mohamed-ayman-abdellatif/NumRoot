
import math

def false_position():

    function=input("Enter your function :")

    def f(x):
        f=eval(function)
        return f # to make read func as math equt

    a=float(input("Enter the value of a :"))
    b=float(input("Enter the value of b :"))
    stop_c=10**-3
    iter=0

    if f(a)*f(b) < 0:
        while iter < 100:
            iter+=1

            if f(b)-f(a) == 0:
                print("Division by zero not possible ")
                break

            p=b-(f(b)*(b-a))/(f(b)-f(a))

            if 0 <= f(p) <=stop_c:
                print("The root is :",p)
                break
            else:
                if f(a)*f(p) < 0:
                    b=p
                else:
                    a=p
        else:
            print("You have reached the maximum number of iterations")

    else:
        print("invalid values for a and b")


def main():
    false_position()

main()

