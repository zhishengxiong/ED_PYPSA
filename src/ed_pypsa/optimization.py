import pypsa


def run_optimization(n: pypsa.Network) -> pypsa.Network:
    """
    Run the network-constrained economic dispatch optimization.

    Parameters
    ----------
    n : pypsa.Network
        A fully-built PyPSA network, ready for optimization.

    Returns
    -------
    pypsa.Network
        Solved PyPSA network containing optimization results.

    Raises
    ------
    RuntimeError
        If the optimization problem is not solved to optimality.
    """
    status, condition = n.optimize()

    print("Condition:", condition)
    print("Status:", status)

    if condition != "optimal":
        raise RuntimeError(f"Optimization failed: {status}, {condition}")

    return n
