# stdlib-only: simulates deferred callbacks reading a shared dict vs per-request deepcopy
from copy import deepcopy
payload = {'language': 'en'}
def run(strategy):
    pending = []
    for item_id in ['24842', '19902', '20154']:
        if strategy == 'shared':
            payload['productNodePath'] = f"/{item_id}/"
            pending.append(lambda: dict(payload))        # callback reads self.payload later
        elif strategy == 'once':
            global_copy = payload_once
            global_copy['productNodePath'] = f"/{item_id}/"
            pending.append(lambda: dict(global_copy))
        else:
            data = deepcopy(payload)
            data['productNodePath'] = f"/{item_id}/"
            pending.append(lambda d=data: dict(d))     # per-request copy
    return [cb()['productNodePath'] for cb in pending]
payload_once = deepcopy(payload)
print('shared', run('shared'))
print('copy_once', run('once'))
print('per_request', run('copy'))
