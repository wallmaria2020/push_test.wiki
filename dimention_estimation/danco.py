import numpy as np
import os
import torch
from tqdm import tqdm
import itertools
from scipy.special import gammainc,iv,digamma,comb
from time import *
import torch.nn.functional as F
import argparse

K = 30
N = 20000
D = 100

def ll(d,r):
    ll_d = N*np.log(K*d) + (d+1)*np.sum(np.log(r)) + (K-1)*np.sum(np.log(1-np.power(r,d)))
    return ll_d
def ro(i, xk1_dis_sorted):
    pass
    #return xk1_dis_sorted[1]/

def cov(m, y=None):
    if y is not None:
        m = torch.cat((m, y), dim=0)
    m_exp = torch.mean(m, dim=1)
    x = m - m_exp[:, None]
    cov = 1 / (x.size(1) - 1) * x.mm(x.t())
    return cov

def angels(xk_hat):
    #angele_begin_time = time()    
    combs_indice = torch.combinations(torch.arange(xk_hat.shape[0]))
    xz = xk_hat[combs_indice[:,0],:]
    xj = xk_hat[combs_indice[:,1],:]
    eps=1e-8
    #angele_end_time = time()
    #print('angle time',angele_end_time-angele_begin_time)
    #cos_theta = torch.sum(xz*xj, dim=1)/(torch.sqrt(torch.sum(xz*xz,dim=1))*torch.sqrt(torch.sum(xj*xj,dim=1))+eps)
    cos_theta = F.cosine_similarity(xz,xj,dim=1, eps=1e-6)
    cos_theta = torch.clamp(cos_theta,-1,1)
    theta_hat = torch.acos(cos_theta)
    

    return theta_hat


def circ_stats(theta_hat):
    
    nu = torch.atan2(torch.sum(torch.sin(theta_hat)),torch.sum(torch.cos(theta_hat)))
    eta = torch.sqrt(torch.pow(torch.mean(torch.cos(theta_hat)),2) + torch.pow(torch.mean(torch.sin(theta_hat)),2))
    tau = 0
    if eta < 0.53:
        tau = 2 * eta + torch.pow(eta,3) + (5*torch.pow(eta,5)/6)
    if eta >= 0.53 and eta <0.85:
        tau = -0.4 + 1.39 * eta + 0.43/(1-eta)
    if eta >= 0.85:
        tau = 1 / (torch.pow(eta,3) - 4*torch.pow(eta,2) + 3*eta)
    nu = nu.cpu().numpy()

    tau = tau.cpu().numpy()
    return nu,tau

def sample_hypersphere(sphere_dimention, n_per_sphere, radius=1):
    r = radius
    ndim = sphere_dimention
    x = np.random.normal(size=(n_per_sphere, ndim))
    ssq = np.sum(x**2,axis=1)
    fr = r*gammainc(ndim/2,ssq/2)**(1/ndim)/np.sqrt(ssq)
    frtiled = np.tile(fr.reshape(n_per_sphere,1),(1,ndim))
    p = np.multiply(x,frtiled)
    return p

def danco_statics(data,d):
    features = torch.from_numpy(data).cuda().float()
    r_hat = np.zeros(N)
    nu_hat = np.zeros(N)
    tau_hat = np.zeros(N)

    for i in range(features.shape[0])[:N]:
        features1 = features[i].cuda().unsqueeze(0)    
        distance = torch.cdist(features1,features,p=2).squeeze()
        sorted_dis, indices = distance.sort()


        
        xk1_dis_sorted = sorted_dis[1:K+2]
        xk1_indices = indices[1:K+2]
        
        if (xk1_dis_sorted[0]<0.001):
            for j in range(1,N):
                xk1_dis_sorted=sorted_dis[1+j:K+2+j]
                xk1_indices = indices[1+j:K+2+j]
                if xk1_dis_sorted[0]>0.001:
                    break
        
        ro_xi = xk1_dis_sorted[0]/xk1_dis_sorted[-1]
        r_hat[i] = ro_xi
        
        k_indices = xk1_indices[:-1]
        xk_hat = (features[k_indices]-(features[indices[0]]))
        try:
            theta_hat = angels(xk_hat).float()
            #circ_begin_time = time()
            nu, tau = circ_stats(theta_hat)
        except:
            combs_indice = torch.combinations(torch.arange(xk_hat.shape[0]))
            xz = xk_hat[combs_indice[:,0],:]
            xj = xk_hat[combs_indice[:,1],:]
            print()
            eps=1e-8
            #angele_end_time = time()
            #print('angle time',angele_end_time-angele_begin_time)
            #cos_theta = torch.sum(xz*xj, dim=1)/(torch.sqrt(torch.sum(xz*xz,dim=1))*torch.sqrt(torch.sum(xj*xj,dim=1))+eps)
            cos_theta = F.cosine_similarity(xz,xj,dim=1, eps=1e-6)
            print(xz[5510])
            print(xj[5510])
            cos_np = cos_theta.cpu().numpy()
            print(np.argwhere(np.isnan(cos_np)))
            print(cos_np[5510])
            arccosnp = torch.acos(cos_theta).cpu().numpy()
            print(np.argwhere(np.isnan(arccosnp)))
        #circ_end_time = time()
        #print('circ time', circ_end_time-circ_begin_time)
        nu_hat[i] = nu
        tau_hat[i] = tau

    max_ll = -float("inf")
    max_ll_d = 1
    for i in range(1,d):
        ll_d = ll(i,r_hat)
        if ll_d > max_ll:
            max_ll = ll_d
            max_ll_d = i
    d_ml = max_ll_d

    mu_nu_hat = np.sum(nu_hat)/(N-1)
    mu_tau_hat = np.sum(tau_hat)/(N-1)
    
    return d_ml,mu_nu_hat,mu_tau_hat

def harmonic(k):
    hk = 0
    for i in range(1,k+1):
        hk = hk+(1/i)
    return hk
    
def kl_angle(real_nu,real_tau,ref_nu,ref_tau):
    i0_tau2 = iv(0,ref_tau)
    i0_tau1 = iv(0,real_tau)
    i1_tau1 = iv(1,real_tau)
    i1_m_tau1 = iv(1,-real_tau)
    kl_a = np.log(i0_tau2/i0_tau1) + ((i1_tau1-i1_m_tau1)/(2*i0_tau1))*(real_tau-ref_tau*np.cos(ref_nu-real_nu))
    return kl_a
def kl_distance(real_d_ml,ref_d_ml):
    kld_a = harmonic(K)*(ref_d_ml/real_d_ml) -1 - harmonic(K-1) - np.log(ref_d_ml/real_d_ml)
    kld_b = np.zeros(K+1)
    for i in range(K+1):
        kld_b[i]=np.power(-1,i)*comb(K,i)*digamma(1+i*real_d_ml/ref_d_ml)
    kld_b = (K-1) * np.sum(kld_b)
    kl_d = kld_a-kld_b
    return kl_d
if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--feature_path', type=str)
    args = parser.parse_args()
    feature_path = args.feature_path

    features  = np.load(feature_path)
    begin_time = time()    
    real_d_ml, real_mu_nu_hat, real_mu_tau_hat = danco_statics(features,D)
    min_kl = float("inf")
    min_d = 1
    for ref_dim in tqdm(range(1,D)):
        
        ref_data = sample_hypersphere(ref_dim,N)
        ref_d_ml, ref_mu_nu_hat, ref_mu_tau_hat = danco_statics(ref_data,ref_dim)
        kl1 = kl_angle(real_mu_nu_hat,real_mu_tau_hat,ref_mu_nu_hat,ref_mu_tau_hat)
        kl2 = kl_distance(real_d_ml,ref_d_ml)
        kl = kl1+kl2
        if kl<min_kl:
            min_kl = kl
            min_d = ref_dim
        print(min_d)
        if ref_dim == 25:
            end_time = time()
            print('d=25',end_time-begin_time)
        if ref_dim == 50:
            end_time = time()
            print('d=50',end_time-begin_time)
        if ref_dim == 100:
            end_time = time()
            print('d=100',end_time-begin_time)
    print(min_d)
    