import networkx as nx
from pyvis.network import Network
from keybert import KeyBERT

kw_model = KeyBERT()

def generate_concept_graph(text, output_html="concept_graph.html"):
    keywords = [kw[0] for kw in kw_model.extract_keywords(text, keyphrase_ngram_range=(1, 2), stop_words='english')[:8]]
    G = nx.Graph()

    for i, word in enumerate(keywords):
        G.add_node(word, label=word)
        if i > 0:
            G.add_edge(keywords[i - 1], word)

    net = Network(height="400px", width="100%", bgcolor="#0e1117", font_color="white")
    net.from_nx(G)
    net.save_graph(output_html)
    return output_html
