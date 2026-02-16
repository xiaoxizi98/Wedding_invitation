from langgraph.graph import StateGraph, END
from app.graph.state import InvitationState
from app.graph.nodes.analyze import analyze_photos
from app.graph.nodes.expand_prompt import expand_prompt
from app.graph.nodes.generate_page import generate_page
from app.graph.nodes.assemble import assemble_files


from app.graph.nodes.generate_childhood import generate_childhood_photo

def build_workflow():
    """
    Build and compile the LangGraph workflow.
    
    Flow: analyze_photos → expand_prompt → generate_page → assemble_files → END
    """
    workflow = StateGraph(InvitationState)

    workflow.add_node("analyze_photos", analyze_photos)
    workflow.add_node("generate_childhood_photo", generate_childhood_photo)
    workflow.add_node("expand_prompt", expand_prompt)
    workflow.add_node("generate_page", generate_page)
    workflow.add_node("assemble_files", assemble_files)

    workflow.set_entry_point("analyze_photos")
    workflow.add_edge("analyze_photos", "generate_childhood_photo")
    workflow.add_edge("generate_childhood_photo", "expand_prompt")
    workflow.add_edge("expand_prompt", "generate_page")
    workflow.add_edge("generate_page", "assemble_files")
    workflow.add_edge("assemble_files", END)

    return workflow.compile()


# Compiled workflow singleton
invitation_workflow = build_workflow()
