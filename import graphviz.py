import graphviz # type: ignore
import os
os.environ["PATH"] += os.pathsep + r"C:\Program Files\Graphviz\bin"

def diagram13_colorful_interconnected():
    """
    Diagram 13: Colorful and Interconnected System Integration Sequence
    
    This function creates a colorful, interconnected diagram with no overlapping nodes or action descriptions.
    """
    dot = graphviz.Digraph(comment='Colorful System Integration Sequence', format='png')
    
    # Set global graph attributes for a landscape layout and a larger canvas.
    dot.attr(rankdir='LR',             # Left-to-right layout (landscape)
             size='14,8!',             # 14 x 8 inches canvas for clear visibility
             bgcolor='white',          
             splines='curved',         # Use curved splines for smoother edges
             nodesep='1.5',            # Increase separation between nodes
             ranksep='1.5',            # Increase horizontal separation
             overlap='false')
    
    # Define diverse colors for nodes.
    node_styles = {
        'User': {'fillcolor': '#FFCCCC', 'label': 'User'},
        'Flask': {'fillcolor': '#CCFFCC', 'label': 'Flask Interface'},
        'Auth': {'fillcolor': '#CCCCFF', 'label': 'Authentication Module'},
        'PHE': {'fillcolor': '#FFFFCC', 'label': 'Patient Hash Engine'},
        'PE': {'fillcolor': '#FFCCFF', 'label': 'Policy Engine'},
        'KM': {'fillcolor': '#CCFFFF', 'label': 'Key Manager'},
        'ENC': {'fillcolor': '#FFD700', 'label': 'Encryption Module'},
        'DATA': {'fillcolor': '#FFA07A', 'label': 'Data Layer'}
    }
    
    # Create all nodes with their individual styles.
    for node, attrs in node_styles.items():
        dot.node(node, label=attrs['label'], shape='ellipse', style='filled',
                 fillcolor=attrs['fillcolor'], fontname='Helvetica', fontsize='14')

    # Define the edges (sequence of interactions) without action descriptions.
    dot.edge('User', 'Flask')
    dot.edge('Flask', 'Auth')
    dot.edge('Auth', 'Flask')
    dot.edge('Auth', 'User', constraint='false')
    dot.edge('User', 'Auth', constraint='false')
    dot.edge('Flask', 'PHE')
    dot.edge('PHE', 'User', constraint='false')
    dot.edge('User', 'PHE', constraint='false')
    dot.edge('PHE', 'Flask', constraint='false')
    dot.edge('Flask', 'PE')
    dot.edge('PE', 'KM')
    dot.edge('KM', 'ENC')
    dot.edge('ENC', 'DATA')
    dot.edge('DATA', 'ENC', constraint='false')
    dot.edge('ENC', 'Flask')

    # Render the diagram to a PNG file. cleanup=True removes the source .dot file.
    dot.render('diagram13_colorful_interconnected', cleanup=True, view=True)

if __name__ == '__main__':
    diagram13_colorful_interconnected()
