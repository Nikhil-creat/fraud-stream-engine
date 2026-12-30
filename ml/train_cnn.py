# pip install torch onnx   (run on Colab; downloads ml/model.onnx)
import torch, torch.nn as nn
def data(n=8000):
    y = torch.randint(0, 2, (n,)).float()
    x = torch.rand(n, 3, 16)
    x[:, 0] *= 0.6; x[:, 2] = 0
    for i in torch.where(y == 1)[0]:
        x[i, 1, -6:] *= 0.02          # burst timing
        x[i, 0, -6:-1] *= 0.15        # tiny probes
        x[i, 0, -1] = 0.7             # cash-out
    return x, y
net = nn.Sequential(nn.Conv1d(3, 16, 3, padding=1), nn.ReLU(), nn.AdaptiveMaxPool1d(1),
                    nn.Flatten(), nn.Linear(16, 1), nn.Sigmoid())
x, y = data(); opt = torch.optim.Adam(net.parameters(), 0.01)
for _ in range(150):
    opt.zero_grad(); nn.functional.binary_cross_entropy(net(x).squeeze(1), y).backward(); opt.step()
xt, yt = data(2000)
with torch.no_grad(): print("synthetic test accuracy", ((net(xt).squeeze(1) > .5) == yt).float().mean().item())
torch.onnx.export(net, torch.zeros(1, 3, 16), "ml/model.onnx", input_names=["x"], dynamo=False)
