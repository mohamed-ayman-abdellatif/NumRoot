def bisection(f, a, b, iterations):

    if f(a) * f(b) >= 0:
        raise ValueError("Invalid interval")

    for i in range(iterations):
        p = (a + b) / 2

        if abs(f(p)) <= 0.001:
            return p

        if f(a) * f(p) < 0:
            b = p
        else:
            a = p
    return p


def central_difference(f, x):
    h = 0.000001

    derivative = (f(x + h) - f(x - h)) / (2 * h)

    return derivative

def newton_raphson(f, x0, iterations):

    x = x0

    for i in range(iterations):

        derivative = central_difference(f, x)

        if derivative == 0:
            raise ValueError("Derivative is zero")

        x_new = x - (f(x) / derivative)

        if abs(f(x_new)) <= 0.001 :
            return x_new

        x = x_new

    return x
