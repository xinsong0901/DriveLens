import streamlit as st
from registry import register_model
from readiness_view import show_draft_readiness
from ui import page_header
from page_presentation import apply_page_polish, workflow

apply_page_polish()
with st.container(key="onboarding", gap="medium"):
    page_header("Add / Research Model", "Register a new driving world model or prepare it for future evaluation.")
    for col, number, title, description in zip(st.columns(2), ["01 / REGISTER", "02 / DISCOVER"],
            ["Add Model Manually", "Research with AI"],
            ["Already know the model? Add its profile directly to your library.",
             "Start with a name or source link, then review an AI-assisted draft."]):
        with col, st.container(border=True, height="stretch", key="polish_path_" + title):
            st.caption(number)
            st.markdown(f"**{title}**")
            st.write(description)
    with st.container(border=True, gap="small", key="polish_manual"):
        st.subheader("Add Model Manually")
        st.caption("Model Name and Short Description are required. Registration does not include benchmark scores.")
        st.caption("Newly registered models default to Needs Evaluation and are not immediately available for direct comparison.")
        with st.form("add_model_form", clear_on_submit=False):
            name = st.text_input("Model Name")
            description = st.text_area("Short Description")
            optional_left, optional_right = st.columns(2)
            with optional_left:
                year = st.text_input("Year (optional)", placeholder="2026")
            with optional_right:
                focus = st.text_input("Research Focus (optional)", placeholder="Geometry, Novel View, Temporal Generation")
            st.caption("Comma-separated tags, for example: Temporal Generation, Geometry, Novel View, Multi-view Generation, Controllable Generation, Language-guided, Open-source, Reconstruction.")
            link_left, link_right = st.columns(2)
            with link_left:
                paper_url = st.text_input("Paper URL (optional)", placeholder="https://...")
            with link_right:
                repository_url = st.text_input("Repository URL (optional)", placeholder="https://...")
            submitted = st.form_submit_button("Register Model")

        if submitted:
            try:
                register_model(name, description, year, focus, paper_url, repository_url)
            except ValueError as error:
                st.error(str(error))
            except OSError:
                st.error("The registry could not be saved. Check local file permissions and try again. Existing registry data has been preserved.")
            else:
                st.success("Model registered successfully.")
                st.info("This model has been added to the Model Library with Needs Evaluation status. It will become available for direct comparison after compatible benchmark results are added.")

    with st.container(border=True, gap="small", key="polish_ai"):
        st.badge("AI-ASSISTED", color="violet")
        st.subheader("Research with AI")
        st.write("Research a newly released driving world model and prepare a structured profile before registration.")
        st.markdown("- Research from model name, paper, project page, or repository\n- Preserve sources for review\n- Review before adding to the Model Library")
        st.subheader("How it works")
        st.write("Research a model, review its sources, and register it for future evaluation.")
        workflow([
            ("Research", "Start from a model name, paper URL, project page, or repository."),
            ("Review", "Check the generated profile and confirm the sources."),
            ("Register", "Add the reviewed model to the Model Library."),
            ("Needs Evaluation", "The model is registered, but benchmark comparison is not available yet."),
        ])
        from research import configured_provider, research_model, register_reviewed_draft, ResearchError, UNKNOWN

        if configured_provider() is None:
            st.info("AI Research requires an OpenAI API key. Set OPENAI_API_KEY in your environment or Streamlit secrets. Manual registration remains available.")
        st.caption("Uses OpenAI web search. Your research query is sent to OpenAI; API usage is billed separately. No registry or benchmark files are sent.")
        with st.form("research_model_form"):
            query = st.text_input("Model name, paper URL, project page, or repository URL")
            research_submitted = st.form_submit_button("Research Model")
        if research_submitted:
            st.session_state.pop("research_draft", None)
            for key in list(st.session_state):
                if key.startswith("review_"):
                    del st.session_state[key]
            try:
                with st.spinner("Researching primary sources..."):
                    st.session_state.research_draft = research_model(query)
            except ResearchError as error:
                st.error(str(error))

        draft = st.session_state.get("research_draft")
        if draft:
            st.subheader("AI Research Draft")
            st.warning("AI-generated research draft — review before adding to the Model Library.")
            for label, value in [("Inputs", draft.inputs), ("Outputs", draft.outputs), ("Datasets", draft.datasets)]:
                st.write(f"{label}: " + (", ".join(value) if value else UNKNOWN))
            st.write("Existing benchmark information: " + draft.benchmark_information)
            st.write("WorldLens evaluation status: " + draft.worldlens_status)
            show_draft_readiness(draft)
            st.caption("Missing information is Unknown. Registration does not add benchmark scores or enable comparison.")
            st.markdown("**Sources**")
            for source in draft.sources:
                st.link_button(source["title"], source["url"])
            with st.expander("Fact sources"):
                for key, refs in draft.field_sources.items():
                    st.write(key.replace("_", " ").title() + ": " + ", ".join(refs))
            with st.form("review_research_draft"):
                reviewed_name = st.text_input("Model Name", value=draft.name, key="review_name")
                reviewed_year = st.text_input("Year", value="" if draft.year == UNKNOWN else draft.year, key="review_year")
                reviewed_description = st.text_area("Summary", value=draft.description, key="review_description")
                reviewed_focus = st.text_input("Research Focus", value=", ".join(draft.focus), key="review_focus")
                reviewed_paper = st.text_input("Paper", value="" if draft.paper_url == UNKNOWN else draft.paper_url, key="review_paper")
                reviewed_repo = st.text_input("Repository", value="" if draft.repository_url == UNKNOWN else draft.repository_url, key="review_repository")
                reviewed_project = st.text_input("Project page", value="" if draft.project_url == UNKNOWN else draft.project_url, key="review_project")
                confirmed = st.checkbox("I have reviewed this draft and want to register it as Needs Evaluation.", key="review_confirm")
                add_draft = st.form_submit_button("Add Draft to Model Library")
            if add_draft:
                if not confirmed:
                    st.error("Review the draft and check the confirmation box before registration.")
                else:
                    try:
                        register_reviewed_draft(draft, reviewed_name, reviewed_description, reviewed_year, reviewed_focus, reviewed_paper, reviewed_repo, reviewed_project)
                    except ValueError as error:
                        st.error(str(error))
                    except OSError:
                        st.error("The registry could not be saved. Check local file permissions and try again.")
                    else:
                        st.success("Model registered successfully.")
                        st.info("This model has been added to the Model Library with Needs Evaluation status. It will become available for direct comparison after compatible benchmark results are added.")
