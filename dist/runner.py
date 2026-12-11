import contextlib
import io
import json
import traceback
import numpy as np


def helpers():
    # Earlier exercises are available even when jumping ahead.
    return dict(
        np=np, arange=np.arange, where=np.where, ones=np.ones, sum=np.sum,
        outer=np.outer, diag=np.diag, eye=np.eye,
        triu=lambda j: np.triu(np.ones((j, j))), cumsum=np.cumsum,
        diff=lambda a, i: np.diff(a, prepend=0),
        vstack=lambda a, b: np.stack([a, b]),
        roll=lambda a, i: np.roll(a, -1), flip=lambda a, i: a[::-1],
        compress=lambda g, v, i: np.pad(v[g], (0, i - g.sum())),
        pad_to=lambda a, i, j: np.pad(a, (0, max(j-i, 0)))[:j],
        sequence_mask=lambda values, length: values * (np.arange(values.shape[1]) < length[:, None]),
        bincount=lambda a, j: np.bincount(a, minlength=j),
        scatter_add=lambda values, link, j: np.bincount(link, values, minlength=j),
        flatten=lambda a, i, j: a.ravel(),
        linspace=lambda i, j, n: np.linspace(i[0], j[0], n),
        heaviside=np.heaviside, repeat=lambda a, d: np.tile(a, (d[0], 1)),
        bucketize=lambda v, boundaries: np.searchsorted(boundaries, v, side='right')
    )


class Capture(io.StringIO):
    def write(self, value):
        super().write(value[:max(0, 8000-self.tell())])
        return len(value)


def show(value):
    if isinstance(value, np.ndarray):
        return np.array2string(value, precision=6, threshold=100, max_line_width=65)[:4000]
    return str(value)[:2000]


def error_text(err):
    frames = [f'Line {f.lineno} in {f.name}' for f in traceback.extract_tb(err.__traceback__)
              if f.filename == 'solution.py']
    return '\n'.join(frames + [f'{type(err).__name__}: {err}'])


def check(submission):
    data = json.loads(submission)
    env = {k: v for k, v in helpers().items() if k in data['available'] or k in ('np','arange','where')}
    logs = Capture()
    try:
        with contextlib.redirect_stdout(logs), contextlib.redirect_stderr(logs):
            exec(compile(data['code'], 'solution.py', 'exec'), env)
            if not callable(env.get(data['name'])):
                raise NameError('Define '+data['name']+' with the original signature.')
    except BaseException as err:
        return json.dumps(dict(text=error_text(err), label='Tests could not start', logs=logs.getvalue()))

    setup_logs = logs.getvalue()
    cases = []
    for case in data['tests']:
        logs = Capture()
        args = [np.array(x) if isinstance(x, list) else x for x in case['args']]
        want = np.asarray(case['want'])
        inputs = '\n'.join(f'{key} = {show(x)}' for key,x in zip(data['params'],args))
        expected = show(want)
        ok = False
        try:
            with contextlib.redirect_stdout(logs), contextlib.redirect_stderr(logs):
                raw = env[data['name']](*args)
                got = np.asarray(raw)
                shape_ok = got.shape == want.shape or (data['name']=='sum' and got.shape==(1,))
                ok = bool(shape_ok and got.dtype.kind in 'biufc' and np.allclose(got, want, atol=1e-6, rtol=1e-5))
                actual = show(got) if got.dtype.kind in 'biufc' else repr(raw)[:4000]
                if not shape_ok:
                    actual += f'\nShape {got.shape}'
                    expected += f'\nShape {want.shape}'
        except BaseException as err:
            actual = error_text(err)
        cases.append(dict(actual=actual, expected=expected, inputs=inputs,
                          logs=(setup_logs+logs.getvalue()).rstrip(), ok=ok))
    count = sum(item['ok'] for item in cases)
    return json.dumps(dict(cases=cases, passed=count==len(cases),
                           label=f'{count} of {len(cases)} tests passed'))
