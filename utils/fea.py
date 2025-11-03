"""
Finite Element Analysis

Original code and CSV files by Pasi Mikkonen.

Reformatting by Hannu Hakalahti.
"""
import os

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import config
import models

# Prevents a RuntimeError if this code is run in a thread.
matplotlib.use("agg")

# The amount of grid points.
N1 = 300
N2 = 300
N = N1 * N2

# The maximum stress of the support allowed.
STRESS_MAX = 0.9e8


def _get_coefficients():
    """
    Get the coefficients of the neural network.
    """
    path_b1 = os.path.join(config.PATH_FEA_CSV, "b1.csv")
    path_b2 = os.path.join(config.PATH_FEA_CSV, "b2.csv")
    path_w1 = os.path.join(config.PATH_FEA_CSV, "w1.csv")
    path_w2 = os.path.join(config.PATH_FEA_CSV, "w2.csv")

    b1 = pd.read_csv(path_b1, delimiter=",", header=None)
    b1 = np.array(b1)
    b1 = b1.T
    b2 = pd.read_csv(path_b2, delimiter=",", header=None)
    b2 = np.array(b2)
    w1 = pd.read_csv(path_w1, delimiter=",", header=None)
    w1 = np.array(w1)
    w2 = pd.read_csv(path_w2, delimiter=",", header=None)
    w2 = np.array(w2)
    return b1, b2, w1, w2


def _get_training_data():
    """
    Get mean values and mean variations of the training data.
    """
    path_mu = os.path.join(config.PATH_FEA_CSV, "mu.csv")
    path_sigma = os.path.join(config.PATH_FEA_CSV, "sigma.csv")

    mu = pd.read_csv(path_mu, delimiter=",", header=None)
    mu = np.array(mu)
    mu = mu.reshape((1, 5))
    sigma = pd.read_csv(path_sigma, delimiter=",", header=None)
    sigma = np.array(sigma)
    sigma = sigma.reshape((1, 5))
    return mu, sigma


def _plot(title: str):
    """Make a plot and save it as a PNG image file."""
    plt.figure(figsize=(8, 8))

    plt.grid()
    plt.axis("equal")
    plt.title(title)
    plt.savefig(config.PATH_FEA_PNG)


def optimize_geometry(inputs: models.FEAInput) -> models.FEAOutput:
    """Optimize the geometry of the support with a Finite Element Analysis.

    The cross section area of the support is minimized so that the
    maximum stress of the support is below the given upper limit.

    :param inputs: Distances D1-D3 of the holes and force F.
    :return: Coordinates for the G code, inputs and output of the FEA.

    """
    # Read the input parameters and convert the millimeters to meters.
    d1 = inputs.d1/1000
    d2 = inputs.d2/1000
    d3 = inputs.d3/1000
    f = inputs.f

    # Coordinates of the holes.
    p1x = 0
    p1y = 0
    p2x = 0
    p2y = -d1
    p3x = d2
    p3y = -d3

    # Distances of the holes.
    p1p3 = np.sqrt((p3x-p1x)**2 + (p3y-p1y)**2)
    p2p3 = np.sqrt((p3x-p2x)**2 + (p3y-p2y)**2)
    p1p2 = np.sqrt((p2x-p1x)**2 + (p2y-p1y)**2)

    r = 0.0075
    R = 2*r

    # Minumum and maximum values of the radii R1 and R2.
    R1min = p1p3/2 - R + 1e-7
    R2min = p2p3/2 - R + 1e-7
    R1max = 1
    R2max = 1

    # Range of the radii R1 and R2.
    rr1 = np.logspace(np.log10(R1min), np.log10(R1max), N1)
    rr2 = np.logspace(np.log10(R2min), np.log10(R2max), N2)

    # Grid points.
    r11, r22 = np.meshgrid(rr1, rr2)

    # Conversion to 1D vectors.
    r1 = r11.reshape(N)
    r2 = r22.reshape(N)

    # Areas of the supports.
    areas = (
        (r1**2 - R**2)*np.arccos(np.sqrt(d2**2 + d3**2)/(2*(R + r1)))
        + (r2**2 - R**2)*np.arccos(np.sqrt(d2**2 + (d1 - d3)**2)/(2*(R + r2)))
        + np.sqrt(d2**2 + d3**2)*np.sqrt(-d2**2 - d3**2 + 4*R**2 + 8*R*r1 + 4*r1**2)/4
        + 2*np.pi*R**2 - (np.pi*r1**2)/2 - (np.pi*r2**2)/2 - 3*np.pi*r**2 + (d1*d2)/2
        + np.sqrt(d2**2 + (d1 - d3)**2)*np.sqrt(4*(R + r2)**2 - d2**2 - (d1 - d3)**2)/4 
        + d1*R
    )

    # Angle of direction of p1p3.
    k_p1p3 = np.arctan2(p3y-p1y, p3x-p1x)
    p1q1 = R + r1
    # Center point of p1p3.
    kp_p1p3x = (p1x + p3x)/2
    kp_p1p3y = (p1y + p3y)/2
    # Distance q1->p1p3.
    l1 = np.sqrt(p1q1**2 - (p1p3/2)**2)
    # Point Q1.
    q1x = kp_p1p3x + l1*np.cos(k_p1p3 + np.pi/2)
    q1y = kp_p1p3y + l1*np.sin(k_p1p3 + np.pi/2)

    # Angle of direction of p2p3.
    k_p2p3 = np.arctan2(p3y-p2y, p3x-p2x)
    p2q2 = R + r2
    # Center point of p2p3.
    kp_p2p3x = (p2x + p3x)/2
    kp_p2p3y = (p2y + p3y)/2
    # Distance q2->p2p3.
    l2=np.sqrt(p2q2**2 - (p2p3/2)**2)
    # Point Q2.
    q2x = kp_p2p3x + l2*np.cos(k_p2p3 - np.pi/2)
    q2y = kp_p2p3y + l2*np.sin(k_p2p3 - np.pi/2)

    # Check if the geometry is valid.

    # The arches are too close to each other (<r) inside the support,
    # i.e. the p3 is on the right side of the q2q1.
    # Vector q2q1.
    ux = q1x - q2x
    uy = q1y - q2y 
    q1q2 = np.sqrt(ux**2 + uy**2) 
    # Vector q2p3        
    vx = p3x - q2x
    vy = p3y - q2y
    # 2D cross product.
    uxv = ux*vy - uy*vx
    condition1 = (q1q2 <= r1 + r2 + r) & (uxv < 0)

    # The arches are too close (<R) to the opposite hole.
    q2p1 = np.sqrt((p1x-q2x)**2 + (p1y-q2y)**2)
    q1p2 = np.sqrt((p2x-q1x)**2 + (p2y-q1y)**2)
    condition2 = (q2p1 < r2 + R) | (q1p2 < r1 + R)

    # The arches are too close (<r) to the vertical line p1p2.
    condition3 = ((q1x < r + r1) & (q1y < p1y)) | ((q2x < r + r2) & (q2y > p2y))

    invalid_geom = condition1 | condition2 | condition3

    # Large area for the invalid geometries.
    areas[invalid_geom] = 10

    # Calculate the stresses.
    xk = np.zeros((N,5))
    xk[:,0] = d1*np.ones(N)
    xk[:,1] = d2*np.ones(N)
    xk[:,2] = d3*np.ones(N)
    xk[:,3] = r1
    xk[:,4] = r2

    mu, sigma = _get_training_data()
    b1, b2, w1, w2 = _get_coefficients()

    # Predicted stress.
    xk_hat = (xk - mu)/sigma # scaling
    zk1 = xk_hat@w1 + b1
    yk1 = np.maximum(zk1, 0)
    yk2 = yk1@w2 + b2
    stress_pred = yk2[:,0]*1e8*f/1000

    # Supports whose stress is below the maximum stress.
    stress_ok = stress_pred <= STRESS_MAX
    stress_pred_ok = stress_pred[stress_ok]

    if len(stress_pred_ok) > 0:
        # The minimum area.
        area_min = np.min(areas[stress_ok])
        ind = np.argmin(areas[stress_ok])    
        # Radii.
        R1_ok = r1[stress_ok]
        R1best = R1_ok[ind]
        R2_ok = r2[stress_ok]
        R2best = R2_ok[ind]
        # The stress of the smallest area.
        stress = stress_pred_ok[ind]
    else:
        # If none of the supports fullfill the condition,
        # find a support with the smallest stress.
        stress = np.min(stress_pred)
        ind = np.argmin(stress_pred)
        area_min = areas[ind]
        R1best = r1[ind]
        R2best = r2[ind]
    
    r1 = R1best
    r2 = R2best

    # Holes.
    k = np.linspace(0, 2*np.pi, 100)
    c = np.cos(k)
    s = np.sin(k)
    rp1x = p1x + r*c
    rp1y = p1y + r*s
    rp2x = p2x + r*c
    rp2y = p2y + r*s
    rp3x = p3x + r*c
    rp3y = p3y + r*s

    # Point Q1.
    k_p1p3 = np.arctan2(p3y-p1y, p3x-p1x)
    p1q1 = R + r1
    kp_p1p3x = (p1x + p3x)/2
    kp_p1p3y = (p1y + p3y)/2
    l1 = np.sqrt(p1q1**2 - (p1p3/2)**2)
    q1x = kp_p1p3x + l1*np.cos(k_p1p3 + np.pi/2)
    q1y = kp_p1p3y + l1*np.sin(k_p1p3 + np.pi/2)

    # Point Q2.
    k_p2p3 = np.arctan2(p3y-p2y, p3x-p2x)
    p2q2 = R + r2
    kp_p2p3x = (p2x + p3x)/2
    kp_p2p3y = (p2y + p3y)/2
    l2 = np.sqrt(p2q2**2 - (p2p3/2)**2)
    q2x = kp_p2p3x + l2*np.cos(k_p2p3 - np.pi/2)
    q2y = kp_p2p3y + l2*np.sin(k_p2p3 - np.pi/2)

    # Sector P1.
    k_p1q1 = np.arctan2(q1y-p1y, q1x-p1x)
    ksP1 = np.pi - k_p1q1  # the angle of the sector
    k = np.linspace(-np.pi, -np.pi-ksP1)
    sp1x = p1x + R*np.cos(k)
    sp1y = p1y + R*np.sin(k)

    # Sector P2.    
    k_p2q2 = np.arctan2(q2y-p2y, q2x-p2x)
    ksP2 = np.pi + k_p2q2
    k = np.linspace(-np.pi, -np.pi+ksP2, 100)
    sp2x = p2x + R*np.cos(k)
    sp2y = p2y + R*np.sin(k)

    # Sector P3.
    k_p3q1 = np.arctan2(q1y-p3y, q1x-p3x)
    p3q1 = np.sqrt((q1x-p3x)**2 + (q1y-p3y)**2) 
    k_p1p3q1 = np.arccos((p1p3**2 + p3q1**2 - p1q1**2)/(2*p1p3*p3q1)) 
    p1p2 = d1
    k_p1p3p2 = np.arccos((p1p3**2 + p2p3**2 - p1p2**2)/(2*p1p3*p2p3))
    p3q2 = p2q2
    k_p2p3q2 = np.arccos((p2p3**2 + p3q2**2 - p2q2**2)/(2*p2p3*p3q2))
    ksP3 = 2*np.pi - k_p1p3q1 - k_p1p3p2 - k_p2p3q2 # the angle of the sector
    k = np.linspace(k_p3q1, k_p3q1-ksP3, 100)
    sp3x = p3x + R*np.cos(k)
    sp3y = p3y + R*np.sin(k)

    # Sector Q1.
    k_q1p1 = np.arctan2(p1y-q1y, p1x-q1x)
    ksQ1 = np.arccos((p1q1**2 + p3q1**2 - p1p3**2)/(2*p1q1*p3q1))
    k = np.linspace(k_q1p1, k_q1p1+ksQ1, 100)
    sq1x = q1x + r1*np.cos(k)
    sq1y = q1y + r1*np.sin(k)

    # Sector Q2.
    k_q2p2 = np.arctan2(p2y-q2y, p2x-q2x)
    ksQ2 = np.arccos((p2q2**2 + p3q2**2 - p2p3**2)/(2*p2q2*p3q2))
    k = np.linspace(k_q2p2, k_q2p2-ksQ2, 100)
    sq2x = q2x + r2*np.cos(k)
    sq2y = q2y + r2*np.sin(k)

    # Create an uncompressed .npz file to which the edge points of the
    # support are stored to.
    np.savez(
        config.PATH_FEA_NPZ,
        p1x=p1x,
        p1y=p1y,
        p2x=p2x,
        p2y=p2y,
        R=R,
        r_p1x=rp1x,
        r_p1y=rp1y,
        r_p2x=rp2x,
        r_p2y=rp2y,
        r_p3x=rp3x,
        r_p3y=rp3y,
        s_p1x=sp1x,
        s_p1y=sp1y,
        s_p2x=sp2x,
        s_p2y=sp2y,
        s_p3x=sp3x,
        s_p3y=sp3y,
        s_q1x=sq1x,
        s_q1y=sq1y,
        s_q2x=sq2x,
        s_q2y=sq2y
    )

    # In the dictionary,
    # (q1p1x, q1p1y) is the first point of the sector Q1
    # (q1p3x, q1p3y) is the last point of the sector Q1
    # (q2p2x, q2p2y) is the first point of the sector Q2
    # (q2p3x, q2p3y) is the last point of the sector Q2
    coordinates = dict(
        r1 = r1,
        r2 = r2,
        p2x = p2x,
        p2y = p2y,
        p3x = p3x,
        p3y = p3y,
        q1x = q1x,
        q1y = q1y,
        q2x = q2x,
        q2y = q2y,
        q1p1x = sq1x[0],
        q1p1y = sq1y[0],
        q1p3x = sq1x[-1],
        q1p3y = sq1y[-1],
        q2p2x = sq2x[0],
        q2p2y = sq2y[0],
        q2p3x = sq2x[-1],
        q2p3y = sq2y[-1]
    )
    # Convert the values from meters to millimeters.
    for key in coordinates:
        coordinates[key] = 1000 * coordinates[key]

    # Plot title.
    title = f"""
        D1 = {d1:.3f}, D2 = {d2:.3f}, D3 = {d3:.3f}, F = {f}, 
        A = {area_min:.4f}, R1 = {R1best:.4f}, R2= {R2best:.4f}
        stress = {stress/1e8:.3f}e8, stress_max = {STRESS_MAX/1e8:.4f}e8,
        """

    plt.figure(figsize=(8,8))

    plt.plot(rp1x, rp1y, "k")
    plt.plot(rp2x, rp2y, "k")
    plt.plot(rp3x, rp3y, "k")
    plt.plot(sp1x, sp1y, "k")
    plt.plot(sp2x, sp2y, "k")
    plt.plot(sp3x, sp3y, "k")
    plt.plot(sq1x, sq1y, "k")
    plt.plot(sq2x, sq2y, "k")
    plt.plot([p1x-R,p2x-R], [p1y,p2y], "k")

    plt.grid()
    plt.axis("equal")
    plt.title(title)
    plt.savefig(config.PATH_FEA_PNG)

    return models.FEAOutput(
        d1=inputs.d1,
        d2=inputs.d2,
        d3=inputs.d3,
        f=inputs.f,
        area=round(area_min, 4),
        r1=round(R1best, 4),
        r2=round(R2best, 4),
        stress=round(stress/1e8, 3),
        coords=coordinates
    )
