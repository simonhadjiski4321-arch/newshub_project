from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin, UserPassesTestMixin
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from comments.models import Comment
from news.models import Article

from .forms import ReportForm, ReportModerationForm
from .models import Report


class ReportCreateView(LoginRequiredMixin, CreateView):
    model = Report
    form_class = ReportForm
    template_name = "reports/report_form.html"

    def dispatch(self, request, *args, **kwargs):
        target_type = kwargs["target_type"]
        if target_type == "article":
            self.target = get_object_or_404(Article, pk=kwargs["target_id"])
        elif target_type == "comment":
            self.target = get_object_or_404(Comment, pk=kwargs["target_id"])
        else:
            raise Http404
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.reporter = self.request.user
        if isinstance(self.target, Article):
            form.instance.article = self.target
        else:
            form.instance.comment = self.target
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["target"] = self.target
        return context

    def get_success_url(self):
        return reverse("reports:report_detail", kwargs={"pk": self.object.pk})


class OwnerOrModeratorMixin(LoginRequiredMixin):
    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.is_superuser or self.request.user.groups.filter(name="Moderators").exists():
            return queryset
        return queryset.filter(reporter=self.request.user)


class ReportDetailView(OwnerOrModeratorMixin, DetailView):
    model = Report
    template_name = "reports/report_detail.html"


class ReportUpdateView(OwnerOrModeratorMixin, UpdateView):
    model = Report
    form_class = ReportForm
    template_name = "reports/report_form.html"

    def get_success_url(self):
        return reverse("reports:report_detail", kwargs={"pk": self.object.pk})


class ReportDeleteView(OwnerOrModeratorMixin, DeleteView):
    model = Report
    template_name = "reports/report_confirm_delete.html"
    success_url = reverse_lazy("accounts:dashboard")


class ReportListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Report
    permission_required = "reports.view_report"
    template_name = "reports/report_list.html"
    context_object_name = "reports"


class ReportModerationUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Report
    form_class = ReportModerationForm
    permission_required = "reports.review_report"
    template_name = "reports/report_moderate_form.html"
    success_url = reverse_lazy("reports:report_list")
