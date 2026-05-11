#!/usr/bin/env python

import os
import numpy as np


import astropy.io.fits as fio
import astropy.stats as stat

import datetime
# parameters

# logging
import logging
logging.basicConfig(format='%(asctime)s %(levelname)s: %(message)s',
                    level=logging.INFO)


# For option
from argparse import ArgumentParser

def get_option():

    argparser = ArgumentParser(fromfile_prefix_chars='@')
    argparser.add_argument('filename',help='path to shuffled file')
#    argparser.add_argument('-c', '--combine', type=int, default=1,
#                           help='combine.number')
    argparser.add_argument('-s', '--surfix', type=str, default='test',
                           help='surfix of saved file name')
#    argparser.add_argument('-dlc', '--drawLearningCurve', type=bool, default=False,
#                           help='Whether to draw learning curve after learning')
    return argparser.parse_args()



# make flat by combining FITS File
def correct_shuffle(filename):


    # create filenames for JHK band from one file name

    fname_j = filename.replace('h26', 'j26')
    fname_h = filename.replace('h26', 'h26')
    fname_k = filename.replace('h26', 'k26')


    # store the three-band data to one file
    images = np.zeros((1024, 1024, 1))
    headers = []

    for fn in [fname_j, fname_h, fname_k]:
        f = fio.open(fn)
    
        #print(f[1].header)
        #f.info()
        # exptime = f[1].header['EXPOS']
        #print(f"{fname.rsplit('/')[-1]} : {exptime:5.1f}")
        images = np.dstack((images, f[1].data))
        #print(images.shape)
        f.close()
    images = images[:,:,1:]

    # shuffle
    """
    Shuffleed images
         J               H               K
    -----------     -----------     ---------
    | J3 | J4 |     | H3 | H2 |     | K1 | K4 |
    -----------     -----------     ---------
    |*K3 | J1 |     | J2 | H1 |     | K2 | H4 |
    -----------     -----------     ---------
      * flipped in X-axis

    correct images
         J               H               K
    -----------     -----------     -----------
    | J2 | J1 |     | H2 | H1 |     | K2 | K1 |
    -----------     -----------     -----------
    | J3 | J4 |     | H3 | H4 |     | K3 | K4 |
    -----------     -----------     -----------

    """
    image_j2 = np.zeros((1024, 1024, 1))
    image_h2 = np.zeros((1024, 1024, 1))
    image_k2 = np.zeros((1024, 1024, 1))

    image_j2[512:,512:,0] = images[512:,:512,0]
    image_j2[512:,:512,0] = images[:512,:512,0]
    image_j2[:512,512:,0] = images[512:,512:,0]
    image_j2[:512,:512,0] = np.flip(images[:512:,:512,2], axis=1)

    image_h2[512:,512:,0] = images[512:,:512,1]
    image_h2[512:,:512,0] = images[:512,:512,1]
    image_h2[:512,512:,0] = images[512:,512:,1]
    image_h2[:512,:512,0] = images[:512,512:,0]

    image_k2[512:,512:,0] = images[:512,512:,2]
    image_k2[512:,:512,0] = images[512:,512:,2]
    image_k2[:512,512:,0] = images[:512,512:,1]
    image_k2[:512,:512,0] = images[512:,:512,2]


    # save file
    for fn,im in zip([fname_j, fname_h, fname_k], [image_j2, image_h2, image_k2]):
        f = fio.open(fn)
    
        newfilename = f"{fn[:-8]}_shuffle.fits.fz"
        f[1].data = im[:,:,0]
        f[1].header['COMMENT'] = "shuffle is corrected"

        f.writeto(newfilename, overwrite=False)
        #print(images.shape)
        f.close()



    return 0



if __name__ == '__main__':

    args = get_option()

    data=correct_shuffle(args.filename)
