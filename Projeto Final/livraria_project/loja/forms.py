from django import forms
from .models import Cliente
from django.utils.text import slugify
from .models import Categoria
from .models import Livro



class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        exclude = ["usuario", "criado_em"]
        widgets = {
            "nome_completo": forms.TextInput(attrs={"placeholder": "Seu nome completo"}),
            "email": forms.EmailInput(attrs={"placeholder": "seu@email.com"}),
            "telefone": forms.TextInput(attrs={"placeholder": "(24) 99999-9999"}),
            "cep": forms.TextInput(attrs={"placeholder": "25600-000"}),
            "endereco": forms.TextInput(attrs={"placeholder": "Rua, avenida, estrada..."}),
            "numero": forms.TextInput(attrs={"placeholder": "Nº"}),
            "complemento": forms.TextInput(attrs={"placeholder": "Apto, bloco, fundos (opcional)"}),
            "bairro": forms.TextInput(attrs={"placeholder": "Bairro"}),
            "cidade": forms.TextInput(attrs={"placeholder": "Cidade"}),
            "estado": forms.TextInput(attrs={"placeholder": "RJ", "maxlength": "2"}),
        }

    def clean_estado(self):
        uf = self.cleaned_data.get("estado", "").strip().upper()
        if len(uf) != 2 or not uf.isalpha():
            raise forms.ValidationError("Informe a sigla do estado com 2 letras (ex.: RJ).")
        return uf

class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ["nome"]
        widgets = {
            "nome": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Ex.: Ficção Científica, Direito, Infantil...",
                }
            ),
        }
        labels = {
            "nome": "Nome da categoria",
        }

    def clean_nome(self):
        nome = self.cleaned_data["nome"].strip()
        if not nome:
            raise forms.ValidationError("Informe o nome da categoria.")

        qs = Categoria.objects.filter(nome__iexact=nome)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("Já existe uma categoria com esse nome.")
        return nome

    def save(self, commit=True):
        instance = super().save(commit=False)
        if hasattr(instance, "slug"):
            instance.slug = slugify(instance.nome)
        if commit:
            instance.save()
        return instance 

class LivroForm(forms.ModelForm):
    class Meta:
        model = Livro
        fields = [
            "titulo",
            "categoria",
            "autor",
            "isbn",
            "sinopse",
            "preco",
            "estoque",
            "capa",
            "ativo",
        ]
        widgets = {
            "titulo": forms.TextInput(attrs={"class": "form-control", "placeholder": "Título do livro"}),
            "categoria": forms.Select(attrs={"class": "form-select"}),
            "autor": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nome do autor"}),
            "isbn": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ex.: 9788575228001"}),
            "sinopse": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "preco": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "min": "0"}),
            "estoque": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
            "capa": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "ativo": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def clean_isbn(self):
        isbn = (self.cleaned_data.get("isbn") or "").strip()
        if not isbn:
            return isbn

        qs = Livro.objects.filter(isbn=isbn)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("Já existe um livro cadastrado com este ISBN.")
        return isbn