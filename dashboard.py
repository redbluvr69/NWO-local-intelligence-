
"""
Local Cognitive Architecture - Streamlit Dashboard
Interactive web interface for the intelligence platform.
"""
import streamlit as st
import sys
import os

# Add scripts to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'scripts'))

from scripts.config import CONFIG
from scripts.ingestion import IngestionPipeline
from scripts.query_engine import QueryEngine
from scripts.agent_orchestrator import run_intelligence_analysis
from scripts.web_research import WebResearchTool
from scripts.graph_store import GraphStore

# Page config
st.set_page_config(
    page_title="Local Cognitive Architecture",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
    }
    .metric-card {
        background: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .report-box {
        background: #1e1e1e;
        color: #d4d4d4;
        padding: 1.5rem;
        border-radius: 0.5rem;
        font-family: 'Courier New', monospace;
        white-space: pre-wrap;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'pipeline' not in st.session_state:
    st.session_state.pipeline = IngestionPipeline()
if 'query_engine' not in st.session_state:
    st.session_state.query_engine = QueryEngine()
if 'web_research' not in st.session_state:
    st.session_state.web_research = WebResearchTool()
if 'history' not in st.session_state:
    st.session_state.history = []

# Sidebar
st.sidebar.markdown("## 🧠 Local Cognitive Architecture")
st.sidebar.markdown("---")

page = st.sidebar.radio("Navigation", [
    "🏠 Dashboard",
    "📥 Ingest Documents",
    "🔍 Query & Analyze",
    "🌐 Web Research",
    "⚖️ Compare Entities",
    "📊 System Stats"
])

# ============== DASHBOARD ==============
if page == "🏠 Dashboard":
    st.markdown('<div class="main-header">Local Cognitive Architecture</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Enterprise-Grade Semantic Intelligence Platform</div>', unsafe_allow_html=True)

    st.markdown("---")

    col1, col2, col3 = st.columns(3)

    try:
        stats = st.session_state.pipeline.get_stats()
        with col1:
            st.metric("Graph Nodes", stats['graph']['nodes'], "FalkorDB")
        with col2:
            st.metric("Graph Edges", stats['graph']['edges'], "Relations")
        with col3:
            st.metric("Vector Chunks", stats['vectors']['vectors_count'], "Qdrant")
    except:
        with col1:
            st.metric("Graph Nodes", "N/A", "Start DBs")
        with col2:
            st.metric("Graph Edges", "N/A", "Start DBs")
        with col3:
            st.metric("Vector Chunks", "N/A", "Start DBs")

    st.markdown("---")

    st.markdown("""
    ### 🚀 Quick Start
    1. **Start Infrastructure**: `docker-compose up -d`
    2. **Ingest Documents**: Go to 📥 Ingest Documents
    3. **Run Analysis**: Go to 🔍 Query & Analyze

    ### 🏗️ Architecture
    - **Graph DB**: FalkorDB (Redis-compatible graph database)
    - **Vector DB**: Qdrant (semantic search)
    - **LLM**: Local model via Ollama/vLLM
    - **Agents**: LangGraph cyclic workflows with self-correction
    - **Ontology**: Schema-driven entity extraction
    """)

# ============== INGEST ==============
elif page == "📥 Ingest Documents":
    st.markdown('<div class="main-header">Document Ingestion</div>', unsafe_allow_html=True)

    st.markdown("Upload documents to build your knowledge graph and vector index.")

    uploaded_files = st.file_uploader(
        "Upload documents (PDF, TXT, MD, DOCX, HTML)",
        type=['pdf', 'txt', 'md', 'docx', 'html'],
        accept_multiple_files=True
    )

    if uploaded_files:
        if st.button("🚀 Ingest All Documents", type="primary"):
            progress = st.progress(0)

            for i, file in enumerate(uploaded_files):
                # Save to source_documents
                save_path = os.path.join("./source_documents", file.name)
                with open(save_path, "wb") as f:
                    f.write(file.getvalue())

                # Ingest
                try:
                    result = st.session_state.pipeline.ingest_file(save_path)
                    st.success(f"✅ {file.name}: {result['chunks']} chunks, {result['entities']} entities, {result['relations']} relations")
                except Exception as e:
                    st.error(f"❌ {file.name}: {str(e)}")

                progress.progress((i + 1) / len(uploaded_files))

            st.balloons()
            st.success("Ingestion complete!")

    # Directory ingestion
    st.markdown("---")
    st.markdown("### 📁 Ingest from Directory")

    if st.button("Ingest ./source_documents/"):
        with st.spinner("Ingesting..."):
            try:
                results = st.session_state.pipeline.ingest_directory()
                st.success(f"Ingested {len(results)} documents")
                for r in results:
                    st.write(f"- {r['source_id']}: {r['chunks']} chunks")
            except Exception as e:
                st.error(f"Error: {e}")

# ============== QUERY & ANALYZE ==============
elif page == "🔍 Query & Analyze":
    st.markdown('<div class="main-header">Intelligence Analysis</div>', unsafe_allow_html=True)

    query = st.text_area(
        "Enter your intelligence query",
        placeholder="e.g., Find structural loopholes in competitor Alpha's technology stack and compare against historical security breaches",
        height=100
    )

    col1, col2 = st.columns(2)
    with col1:
        mode = st.selectbox("Query Mode", ["hybrid", "vector", "graph", "deep"])
    with col2:
        max_iter = st.slider("Max Iterations", 1, 10, 3)

    if st.button("🧠 Run Deep Analysis", type="primary"):
        if not query:
            st.warning("Please enter a query")
        else:
            with st.spinner("Running intelligence analysis... This may take several minutes."):
                try:
                    result = run_intelligence_analysis(query, max_iterations=max_iter)

                    # Display results
                    st.markdown("---")
                    st.markdown(f"### 📋 Final Report (Confidence: {result['confidence']:.2f})")
                    st.markdown(f"**Iterations:** {result['iterations']}")

                    st.markdown('<div class="report-box">' + result['report'].replace('<', '&lt;').replace('>', '&gt;') + '</div>', unsafe_allow_html=True)

                    # Loopholes
                    if result['loopholes']:
                        with st.expander("🎯 Loopholes Found"):
                            for i, loophole in enumerate(result['loopholes'], 1):
                                st.markdown(f"**{i}.** {loophole[:500]}...")

                    # Patterns
                    if result['patterns']:
                        with st.expander("📊 Patterns Identified"):
                            for i, pattern in enumerate(result['patterns'], 1):
                                st.markdown(f"**{i}.** {pattern[:500]}...")

                    # Add to history
                    st.session_state.history.append({
                        "query": query,
                        "result": result
                    })

                except Exception as e:
                    st.error(f"Analysis failed: {str(e)}")
                    st.info("Make sure Docker containers are running: docker-compose up -d")

    # Quick query
    st.markdown("---")
    st.markdown("### ⚡ Quick Query")

    quick_query = st.text_input("Quick search the knowledge base")
    if quick_query:
        with st.spinner("Searching..."):
            try:
                result = st.session_state.query_engine.query(quick_query, mode=mode)
                st.markdown(f"**Sources:** {', '.join(result['sources'])}")
                st.markdown(f"**Analysis:**\n{result['analysis']}")
            except Exception as e:
                st.error(f"Query failed: {e}")

# ============== WEB RESEARCH ==============
elif page == "🌐 Web Research":
    st.markdown('<div class="main-header">Web Research</div>', unsafe_allow_html=True)

    topic = st.text_input("Research Topic", placeholder="e.g., quantum computing security threats 2026")

    col1, col2 = st.columns(2)
    with col1:
        depth = st.slider("Research Depth", 1, 10, 3)
    with col2:
        save_docs = st.checkbox("Save to source_documents", value=True)

    if st.button("🔬 Conduct Research", type="primary"):
        if not topic:
            st.warning("Please enter a topic")
        else:
            with st.spinner("Researching web sources..."):
                try:
                    result = st.session_state.web_research.research_topic(topic, depth=depth)

                    st.markdown(f"### 📋 Research: {result['topic']}")
                    st.markdown(f"**Queries used:** {', '.join(result['queries_used'])}")
                    st.markdown(f"**Pages fetched:** {result['pages_fetched']}")

                    st.markdown("### 📝 Synthesis")
                    st.markdown(result['synthesis'])

                    # Sources
                    with st.expander("🔗 Sources"):
                        for page in result['raw_pages']:
                            st.markdown(f"**[{page['title']}]({page['url']})**")

                    if save_docs:
                        filepath = st.session_state.web_research.save_to_documents(result)
                        st.success(f"Saved to: {filepath}")

                except Exception as e:
                    st.error(f"Research failed: {e}")

# ============== COMPARE ==============
elif page == "⚖️ Compare Entities":
    st.markdown('<div class="main-header">Entity Comparison</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        entity_a = st.text_input("Entity A", placeholder="e.g., Bitcoin")
    with col2:
        entity_b = st.text_input("Entity B", placeholder="e.g., Ethereum")

    if st.button("⚖️ Compare", type="primary"):
        if entity_a and entity_b:
            with st.spinner("Analyzing entities..."):
                try:
                    result = st.session_state.query_engine.compare_entities(entity_a, entity_b)

                    if "error" in result:
                        st.error(result["error"])
                    else:
                        st.markdown(f"### Comparison: {result['entity_a']} vs {result['entity_b']}")
                        st.markdown(result['comparison'])

                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric(f"{result['entity_a']} Connections", result['graph_data']['a_connections'])
                        with col2:
                            st.metric(f"{result['entity_b']} Connections", result['graph_data']['b_connections'])
                except Exception as e:
                    st.error(f"Comparison failed: {e}")

# ============== STATS ==============
elif page == "📊 System Stats":
    st.markdown('<div class="main-header">System Statistics</div>', unsafe_allow_html=True)

    try:
        stats = st.session_state.pipeline.get_stats()

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 🕸️ Graph Database (FalkorDB)")
            st.metric("Total Nodes", stats['graph']['nodes'])
            st.metric("Total Edges", stats['graph']['edges'])

            st.markdown("**Entity Types:**")
            for et in stats['graph']['entity_types']:
                st.progress(et['count'] / max(stats['graph']['nodes'], 1), 
                           text=f"{et['type']}: {et['count']}")

        with col2:
            st.markdown("### 🔢 Vector Store (Qdrant)")
            st.metric("Total Chunks", stats['vectors']['vectors_count'])
            st.metric("Dimension", stats['vectors']['dimension'])
            st.metric("Indexed Vectors", stats['vectors']['indexed_vectors_count'])

        # Community summary
        st.markdown("---")
        st.markdown("### 🏘️ Graph Communities")

        try:
            graph = GraphStore()
            communities = graph.get_community_summary()
            for comm in communities:
                with st.expander(f"Community: {comm['community']} ({comm['size']} entities)"):
                    st.write(f"Sample members: {', '.join(comm['sample_members'][:10])}")
        except:
            st.info("Graph communities not available")

    except Exception as e:
        st.error(f"Failed to load stats: {e}")
        st.info("Make sure databases are running: docker-compose up -d")
