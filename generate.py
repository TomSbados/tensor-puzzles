"""Build fixed NumPy fixtures for the browser."""
import json
import numpy as np

puzzles = []
rng = np.random.default_rng(470)
def add(signature, prompt, hint, ref, *cases):
    name, params = signature[:-1].split('(')
    tests = []
    for case in cases:
        args = [np.array(x) if isinstance(x,list) else x for x in case]
        tests.append(dict(args=[np.asarray(x).tolist() for x in args], want=np.asarray(ref(*args)).tolist()))
    puzzles.append(dict(name=name, params=params.split(', '), prompt=prompt, hint=hint, tests=tests))

v = [3,-1,4,2]
w = [2,0,1,-3]
m = [[2,3,-1],[0,4,5]]
vec = [(v,), ([7],), (w,), (rng.integers(-8,8,7),)]
sizes = [(5,), (1,), (3,), (8,)]
pairs = [(a,len(a)) for a, in vec]
add('ones(i)', 'Create a one-dimensional tensor of length i filled with ones.', 'Start with arange(i). What happens if you multiply every element by zero?', np.ones, *sizes)
add('sum(a)', 'Add all elements of a. Return a scalar or a vector of length one.', 'Take the dot product with a vector of ones.', np.sum, *vec)
add('outer(a, b)', 'Multiply every element of a by every element of b. Return a matrix with one row per element of a.', 'Add a column axis to a with [:, None].', np.outer, ([1,2,3],[4,-2]), (v,w), ([3],v), (w,[0]))
add('diag(a)', 'Extract the main diagonal of a square matrix as a vector.', 'Index both axes with the same increasing positions.',np.diag, ([[2,3],[1,4]],), ([[0]],), (rng.integers(-8,8,(5,5)),))
add('eye(j)', 'Build a j × j identity matrix. Only the main diagonal contains ones.', 'Compare row positions with column positions.', np.eye, (3,), *sizes)
add('triu(j)', 'Build a j × j matrix with ones on and above the diagonal and zeros below.', 'Which index is larger above the diagonal?',lambda j:np.triu(np.ones((j,j))), (3,), *sizes)
add('cumsum(a)', 'Return the running totals of a, including the current element.', 'Think of each prefix as a column of triu.', np.cumsum,*vec)
add('diff(a, i)', 'Keep the first element. Subtract the previous element from each remaining value. i is the vector length.', 'Shift the indices by one and mask the wrapped value.',lambda a,i:np.diff(a,prepend=0), *pairs)
add('vstack(a, b)', 'Stack two equal-length vectors into a matrix with a on top.', 'Use where with a two-row condition.',lambda a,b:np.stack([a,b]), (v,w), ([0],[1]), (w,v))
add('roll(a, i)', 'Rotate a one position left. Move its first element to the end. i is the length.', 'Use the remainder operator to wrap indices.',lambda a,i:np.roll(a,-1), *pairs)
add('flip(a, i)', 'Reverse the order of a vector of length i.', 'Try a negative slice step.',lambda a,i:a[::-1], *pairs)
add('compress(g, v, i)', 'Move the values selected by boolean mask g to the front in order. Fill the rest of the i positions with zeros.', 'Use a cumulative count of true entries to find each destination.',lambda g,v,i:np.pad(v[g],(0,i-g.sum())), ([True,False,True,False],v,4), ([False], [5],1), ([True,True],[1,2],2), ([False,True,True,False],w,4))
add('pad_to(a, i, j)', 'Resize a vector of length i to length j. Trim from the right or append zeros.', 'Use modulo for safe indexing, then mask positions beyond the input.',lambda a,i,j:np.pad(a,(0,max(j-i,0)))[:j], (v,4,6), (v,4,2), ([2],1,1), ([1],1,5))
add('sequence_mask(values, length)', 'Keep the first length[r] entries of each row r. Replace later entries with zeros.', 'Compare a row of column indices with a column of lengths.',lambda values,length:values*(np.arange(values.shape[1])<length[:,None]), (m,[1,2]), (m,[3,0]), ([[2]],[1]))
add('bincount(a, j)', 'Count each integer from 0 through j − 1 in a. Include empty bins.', 'Compare every input to every bin, then reduce using @.',lambda a,j:np.bincount(a,minlength=j), ([1,0,1,3],4), ([0],3), ([2,2,2,1],3))
add('scatter_add(values, link, j)', 'Add each value to the bin given by its matching link. Return j bin totals.', 'Use the values as weights in a bin membership matrix.',lambda values,link,j:np.bincount(link,weights=values,minlength=j), (v,[1,0,1,3],4), (w,[0,0,0,0],1), ([5],[2],4))
add('flatten(a, i, j)', 'Read an i × j matrix row by row into a single vector.', 'Divide flat positions by j to get rows. The remainder gives columns.',lambda a,i,j:a.ravel(), (m,2,3), ([[2],[1]],2,1), ([v],1,4))
add('linspace(i, j, n)', 'Create n equally spaced values from i to j inclusive. Both endpoints are length-one tensors. For n = 1 return i.', 'Add a boolean correction to the denominator when n equals one.',lambda i,j,n:np.linspace(i[0],j[0],n), ([1],[3],5), ([2],[-1],1), ([-2],[3],4), ([4],[0],3))
add('heaviside(a, b)', 'Return zero for negative entries of a and one for positive entries. At zeros use the corresponding value of b.', 'Separate the positive and zero cases with two masks.', np.heaviside, ([-3,0,2],[1,4,2]), (w,v), ([0],[-1]))
add('repeat(a, d)', 'Stack d[0] copies of a as rows of a matrix. d is a length-one tensor.', 'Broadcast against a column of ones.',lambda a,d:np.tile(a,(d[0],1)), (v,[2]), ([1],[3]), (w,[1]))
add('bucketize(v, boundaries)', 'For each value, count the sorted boundaries less than or equal to it.', 'Build a matrix of comparisons and count matches per row.',lambda v,b:np.searchsorted(b,v,side='right'), (v,[0,2,4]), (w,[0]), ([1,2,5],[1,2,3,4]))
add('item_similarity(R)', 'Rows of R are users and columns are items. Return the item-by-item cosine similarity matrix. An unrated item has zero similarity to every item, including itself.', 'Normalize columns with np.linalg.norm along axis 0. Replace zero divisors with one.',lambda r:(r.T@r)/np.where((d:=np.outer(np.linalg.norm(r,axis=0),np.linalg.norm(r,axis=0)))==0,1,d), ([[1,1,0],[1,0,1]],), ([[0,2],[0,3]],), (rng.random((5,4)),))
add('collaborative_filter(R, S)', 'Predict missing ratings using item similarity S. For each user and target item, average their nonzero ratings weighted by the corresponding column of S. Divide by the sum of absolute weights for rated items. Return zero for known ratings or no support.', 'Use R @ S for totals and a rated mask @ abs(S) for weights.',lambda r,s:np.where(r!=0,0,(r@s)/np.where((d:=(r!=0)@abs(s))==0,1,d)), ([[5,0,2],[0,3,0]],[[1,.5,0],[.5,1,.5],[0,.5,1]]), ([[0,0],[0,4]],[[1,-.2],[-.2,1]]), ([[1,0],[0,2]],np.eye(2)))
add('factorize(R, U, V, lr)', 'Take one gradient descent step on ½ times the sum of squared errors over nonzero ratings in R. Rows of U and V are user and item factors. Predict with U @ V.T. Update both from the original factors using learning rate lr. Return the updated prediction matrix.', 'Mask residuals E at missing ratings. Gradients are E @ V and E.T @ U.',lambda r,u,v,lr:(u-lr*(e:=(u@v.T-r)*(r!=0))@v)@(v-lr*e.T@u).T, ([[4,0],[2,3]],[[1],[2]],[[1],[1]],.1), (m,np.eye(2),rng.random((3,2)),.02), ([[0]],[[1]],[[2]],.5))
add('two_tower(X, Y, W, B)', 'Build separate user and item towers. Project user rows X with W and item rows Y with B. Apply ReLU to each projection, then score every user–item pair by dot product. Return a users × items matrix.', 'Use np.maximum for ReLU. Transpose the item embeddings before scoring.',lambda x,y,w,b:np.maximum(x@w,0)@np.maximum(y@b,0).T, ([[1,2]],[[1],[2]],[[1,0],[-1,1]],[[2,1]]), (m,np.eye(4),rng.normal(size=(3,2)),rng.normal(size=(4,2))), ([[-1]],[[1]],[[1]], [[2]]))
add('chain_rule(x, w, b, y)', 'Compute the gradient with respect to w for the scalar loss ½(h − y)², where h = tanh(x @ w + b). Inputs x and w are vectors. Return a vector with the same shape as w.', 'Multiply the loss derivative by 1 − h² and the derivative of the linear expression.',lambda x,w,b,y:(h:=np.tanh(x@w+b)-y)*(1-(h+y)**2)*x, ([1,2],[2,-1],0,1), (w,[.1,.3,.2,-.1],.2,-.5), ([-2],[.5],1.5,.75))
with open('dist/puzzles.json','w') as f:
    json.dump(puzzles,f,indent=2)
