import numpy as np
import os
import torch
from tqdm import tqdm
from scipy.stats import pearsonr
from sklearn import linear_model
from math import sqrt
from scipy.spatial.distance import pdist, squareform
K = 300
N = 100000
D = 100

def estimate(k1,k2,fraction=0.9,verbose=False):    
    '''
        Estimates the intrinsic dimension of a system of points from
        the matrix of their distances X
        
        Args:
        X : 2-D Matrix X (n,n) where n is the number of points
        fraction : fraction of the data considered for the dimensionality
        estimation (default : fraction = 0.9)
        Returns:            
        x : log(mu)    (*)
        y : -(1-F(mu)) (*)
        reg : linear regression y ~ x structure obtained with scipy.stats.linregress
        (reg.slope is the intrinsic dimension estimate)
        r : determination coefficient of y ~ x
        pval : p-value of y ~ x
            
        (*) See cited paper for description
        
        Usage:
            
        _,_,reg,r,pval = estimate(X,fraction=0.85)
            
        The technique is described in : 
            
        "Estimating the intrinsic dimension of datasets by a 
        minimal neighborhood information"       
        Authors : Elena Facco, Maria d’Errico, Alex Rodriguez & Alessandro Laio        
        Scientific Reports 7, Article number: 12140 (2017)
        doi:10.1038/s41598-017-11873-y
    
    '''             
     


    zeros = np.where(k1 == 0)[0]
    if verbose:
        print('Found n. {} elements for which r1 = 0'.format(zeros.shape[0]))
        print(zeros)

    degeneracies = np.where(k1 == k2)[0]
    if verbose:
        print('Found n. {} elements for which r1 = r2'.format(degeneracies.shape[0]))
        print(degeneracies)

    good = np.setdiff1d(np.arange(k1.shape[0]), np.array(zeros) )
    good = np.setdiff1d(good,np.array(degeneracies))
    
    if verbose:
        print('Fraction good points: {}'.format(good.shape[0]/Y.shape[0]))
    
    k1 = k1[good]
    k2 = k2[good]    
    
    # n.of points to consider for the linear regression
    npoints = int(np.floor(good.shape[0]*fraction))

    # define mu and Femp
    N = good.shape[0]
    mu = np.sort(np.divide(k2, k1), axis=None,kind='quicksort')
    Femp = (np.arange(1,N+1,dtype=np.float64) )/N
    
    # take logs (leave out the last element because 1-Femp is zero there)
    x = np.log(mu[:-2])
    y = -np.log(1 - Femp[:-2])

    # regression
    regr = linear_model.LinearRegression(fit_intercept=False)
    regr.fit(x[0:npoints,np.newaxis],y[0:npoints,np.newaxis]) 
    r,pval = pearsonr(x[0:npoints], y[0:npoints])  
    return x,y,regr.coef_[0][0],r,pval                    
def load_image(path):
	input_fname_pattern = "*.jpg"
	files = glob(os.path.join("./cropface64",input_fname_pattern))

	new_width = 64
	new_height = 64


	ret = np.zeros([dataset_size,new_width,new_height,3],dtype='float32')
	for i in range(dataset_size):
		img = imread(files[i])
		ret[i] = img
		if i%1000 == 0:
			print("loading_images:#{0:5d}".format(i))
	return ret/255.0
    
if __name__ == '__main__':
    
    dis_dir = '/home/song/dimention_estimate/distance_vgg_200k'
    features  = np.load('vgg_features.npy')
    features = torch.from_numpy(features).cuda()
    k1 = np.zeros(N)
    k2 = np.zeros(N)
    for i in tqdm(range(features.shape[0])[:N]):
        features1 = features[i].cuda().unsqueeze(0)    
        distance = torch.cdist(features1,features,p=2).squeeze()
        sorted_dis, indices = distance.sort()
        k1[i] = sorted_dis[1]
        k2[i] = sorted_dis[2]
    
    x,y,reg,r,pval = estimate(k1,k2)
    print('x=   ',x)
    print('y=',y)
    print('reg=',reg)
    print('r=',r)
    print('pval=',pval)