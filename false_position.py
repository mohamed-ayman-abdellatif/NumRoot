def false_position(f, a, b, tol, max_iter):
    #define the names for the iteration table 
    # a is starting point,b is ending point
    headers = ["Iter", "a", "b", "xr", "f(xr)", "Error"]
    #store results for every iteration
    rows = []
    # no initial value for p to calculate the error 
    previous_p = None
    #count number of iteration 
    iter = 0
    if max_iter <= 0:
        return {
            "root": None,
            "f_root": None,
            "iterations": 0,
            "converged": False,
            "headers": headers,
            "rows": rows,
            "error_message": "Maximum iterations must be greater than 0"
        }
    #if the function value at the starting point is zero return the result
    if f(a) == 0:
        return {
            "root": a,
            "f_root": f(a),
            "iterations": 0,
            "converged": True,
            "headers": headers,
            "rows": rows,
            "error_message": None
        }
    #if the function value at the ending point is zero return the result
    if f(b) == 0:
        return {
            "root": b,
            "f_root": f(b),
            "iterations": 0,
            "converged": True,
            "headers": headers,
            "rows": rows,
            "error_message": None
        }
     #check sign condition 
    if f(a) * f(b) >= 0:
        return {
            "root": None,
            "f_root": None,
            "iterations": 0,
            "converged": False,
            "headers": headers,
            "rows": rows,
            "error_message": "Invalid values for a and b"
        }
     #loop for iterations(repeat until max iter)
    while iter < max_iter:
        iter += 1
        # check stopping cond.(can't divide by zero)
        if f(b) - f(a) == 0:
            return {
                "root": None,
                "f_root": None,
                "iterations": iter,
                "converged": False,
                "headers": headers,
                "rows": rows,
                "error_message": "Division by zero not possible"
            }
        #the main rule 
        p = b - (f(b) * (b - a)) / (f(b) - f(a))

        if previous_p is None:
            error = None #first iteration (no error calculation)
        else:   # calculate the error from second iteration
            error = abs(p - previous_p)
        #add current iteration result to the table(rows)
        rows.append([iter, a, b, p, f(p), error])
        #save the new p in previous p for next iteration 
        previous_p = p
        #stopping condition (if the function value approximatly within the range of tol )
        if abs(f(p)) <= tol:
            return {
                "root": p,
                "f_root": f(p),
                "iterations": iter,
                "converged": True,
                "headers": headers,
                "rows": rows,
                "error_message": None
            }
        #Update the interval based on the sign change
        if f(a) * f(p) < 0:
            b = p
        else:
            a = p
    # if max iteration reached return the last value of p 
    return {
        "root": p,
        "f_root": f(p),
        "iterations": iter,
        "converged": False,
        "headers": headers,
        "rows": rows,
        "error_message": "Maximum number of iterations reached"
    }


if __name__ == "__main__":
    pass


