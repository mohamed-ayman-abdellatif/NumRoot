
def secant(f, x0, x1, tol, max_iter):
    #define the names for the iteration table
    headers = ["Iter", "a", "b", "xr", "f(xr)", "Error"]
    # Store the results of each iteration
    rows = []
    # no initial value for p to calculate the error
    previous_p = None
    #count number of iteration
    iter = 0
    #loop for iterations (repeat until max iter)
    while iter < max_iter:
        iter += 1
        # check stopping cond.(can't divide by zero)
        if f(x1) - f(x0) == 0:
            return {
                "root": None,
                "f_root": None,
                "iterations": iter,
                "converged": False,
                "headers": headers,
                "rows": rows,
                "error_message": "Division by zero not possible"
            }
        #main rule
        p = x1 - (f(x1) * (x1 - x0)) / (f(x1) - f(x0))

        if previous_p is None:#first iteration(no error calculation)
            error = None
        else: # calculate the error from second iteration
            error = abs(p - previous_p)
         #add current iteration result to the table(rows)
        rows.append([iter, x0, x1, p, f(p), error])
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
        #update to new points for next iteration 
        x0 = x1
        x1 = p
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
