from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse

from . import manual_services


@login_required
def manual_home(request):
    stage = request.GET.get("stage") or None
    selected_doc = request.GET.get("doc") or manual_services.first_doc_path(stage)
    if selected_doc:
        url = reverse("manual-view", kwargs={"doc_path": selected_doc})
        query = request.GET.urlencode()
        return redirect(f"{url}?{query}" if query else url)
    return render_manual(request, current_doc=None, current_stage=stage)


@login_required
def manual_view(request, doc_path):
    current_doc = manual_services.load_document(doc_path)
    current_stage = request.GET.get("stage") or current_doc.stage
    return render_manual(request, current_doc=current_doc, current_stage=current_stage)


@login_required
def manual_raw(request, doc_path):
    current_doc = manual_services.load_document(doc_path)
    response = HttpResponse(current_doc.raw_content, content_type="text/plain; charset=utf-8")
    response["Content-Disposition"] = f'inline; filename="{current_doc.relative_path.rsplit("/", 1)[-1]}"'
    return response


def render_manual(request, current_doc, current_stage=None):
    query = request.GET.get("q", "")
    stage_options = manual_services.build_stage_options()
    stage_file_map = manual_services.build_stage_file_map()
    if not current_stage and stage_options:
        current_stage = stage_options[0]["value"]
    stage_groups = [
        {
            "value": stage["value"],
            "label": stage["label"],
            "files": stage_file_map.get(stage["value"], []),
        }
        for stage in stage_options
    ]
    context = {
        "active_nav": "manual",
        "manual_stats": manual_services.manual_stats(),
        "manual_stage_options": stage_options,
        "manual_stage_file_map": stage_file_map,
        "manual_stage_groups": stage_groups,
        "current_stage_files": stage_file_map.get(current_stage, []),
        "current_stage": current_stage,
        "current_doc": current_doc,
        "selected_doc_path": current_doc.relative_path if current_doc else "",
        "search_query": query,
        "search_results": manual_services.search_documents(query, current_stage),
    }
    return render(request, "manual/manual.html", context)
