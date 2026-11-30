from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import UserCreateForm, UserUpdateForm

User = get_user_model()


class UserManagementMixin(LoginRequiredMixin, PermissionRequiredMixin):
    model = User
    login_url = "login"


class UserObjectManagementMixin(UserManagementMixin):
    def get_queryset(self):
        queryset = super().get_queryset()
        if not self.request.user.is_superuser:
            queryset = queryset.exclude(is_superuser=True)
        return queryset


class UserListView(UserManagementMixin, ListView):
    template_name = "useradmin/user_list.html"
    context_object_name = "users"
    permission_required = "auth.view_user"
    queryset = User.objects.order_by("username")


class UserDetailView(UserObjectManagementMixin, DetailView):
    template_name = "useradmin/user_detail.html"
    context_object_name = "managed_user"
    permission_required = "auth.view_user"


class UserCreateView(UserManagementMixin, CreateView):
    form_class = UserCreateForm
    template_name = "useradmin/user_form.html"
    permission_required = "auth.add_user"
    success_url = reverse_lazy("useradmin:lista")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Adicionar usuário"
        context["submit_label"] = "Criar usuário"
        return context


class UserUpdateView(UserObjectManagementMixin, UpdateView):
    form_class = UserUpdateForm
    template_name = "useradmin/user_form.html"
    context_object_name = "managed_user"
    permission_required = "auth.change_user"
    success_url = reverse_lazy("useradmin:lista")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = f"Editar usuário: {self.object.username}"
        context["submit_label"] = "Salvar alterações"
        return context


class UserDeleteView(UserObjectManagementMixin, DeleteView):
    template_name = "useradmin/user_confirm_delete.html"
    context_object_name = "managed_user"
    permission_required = "auth.delete_user"
    success_url = reverse_lazy("useradmin:lista")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Excluir usuário"
        return context
