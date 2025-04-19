import torch
import torch_geometric
from torch_geometric.data import Data, DataLoader
from torch_geometric.nn import GCNConv, global_mean_pool
import svgpathtools

###Script para GNN (Glyphs como Grafos Vectoriales)

# Configuración
NUM_NODE_FEATURES = 5  # [x, y, type, cp1_x, cp1_y]
LATENT_DIM = 64

# Convertir SVG a Grafo
def svg_to_graph(svg_path):
    paths, _ = svgpathtools.svg2paths(svg_path)
    nodes, edges = [], []
    
    for path in paths:
        for seg in path:
            # Nodos: puntos inicial, final y controles
            nodes.append([seg.start.real, seg.start.imag, 0, 0, 0])  # Tipo 0 = punto inicial
            nodes.append([seg.end.real, seg.end.imag, 1, 0, 0])     # Tipo 1 = punto final
            
            if isinstance(seg, svgpathtools.QuadraticBezier):
                nodes.append([seg.control.real, seg.control.imag, 2, 0, 0])  # Tipo 2 = control
                edges += [(len(nodes)-3, len(nodes)-1), (len(nodes)-1, len(nodes)-2)]
    
    return Data(
        x=torch.tensor(nodes, dtype=torch.float),
        edge_index=torch.tensor(edges, dtype=torch.long).t().contiguous()
    )

# Modelo GNN (Graph Autoencoder)
class GlyphGNN(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.encoder = torch.nn.Sequential(
            GCNConv(NUM_NODE_FEATURES, 32),
            GCNConv(32, LATENT_DIM)
        )
        
        self.decoder = torch.nn.Sequential(
            torch.nn.Linear(LATENT_DIM, 64),
            torch.nn.Linear(64, NUM_NODE_FEATURES + 1)  # +1 para predecir existencia de arista
        )

    def forward(self, data):
        # Encoder
        x, edge_index = data.x, data.edge_index
        x = self.encoder[0](x, edge_index).relu()
        x = self.encoder[1](x, edge_index)
        z = global_mean_pool(x, data.batch)
        
        # Decoder
        out = self.decoder(z)
        return out[:, :NUM_NODE_FEATURES], torch.sigmoid(out[:, -1])

# Entrenamiento
dataset = [svg_to_graph(f) for f in glob.glob("glyphs/*.svg")]
loader = DataLoader(dataset, batch_size=4, shuffle=True)
model = GlyphGNN()
optimizer = torch.optim.Adam(model.parameters(), lr=0.001)

for epoch in range(100):
    for batch in loader:
        optimizer.zero_grad()
        node_pred, edge_pred = model(batch)
        
        # Pérdida: posición de nodos + existencia de aristas
        node_loss = torch.nn.MSELoss()(node_pred, batch.x)
        edge_loss = torch.nn.BCELoss()(edge_pred, batch.edge_attr)
        loss = node_loss + edge_loss
        
        loss.backward()
        optimizer.step()

# Generar nuevo glifo
def generate_glyph_gnn():
    model.eval()
    random_latent = torch.randn(1, LATENT_DIM)
    nodes, edges = model.decoder(random_latent)
    
    # Convertir a SVG (simplificado)
    svg = "<svg>"
    for i, (x, y, *_) in enumerate(nodes):
        if edges[i] > 0.5:  # Si hay arista
            svg += f"<path d='M {x} {y} ...'/>"  # Implementar lógica de Bezier aquí
    return svg

print(generate_glyph_gnn())
