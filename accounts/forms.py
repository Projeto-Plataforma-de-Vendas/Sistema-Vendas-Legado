from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import (
    validate_password,
    password_validators_help_text_html,
)
from django.core.exceptions import ValidationError

from .models import Funcionario

User = get_user_model()


class FuncionarioForm(forms.ModelForm):
    """Form for Funcionario model"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ensure address/contact fields are optional at the form level
        for f in ('telefone', 'celular', 'cep', 'endereco', 'numero', 'complemento', 'bairro', 'cidade', 'estado'):
            if f in self.fields:
                self.fields[f].required = False
    
    class Meta:
        model = Funcionario
        fields = [
            'nome', 'rg', 'cpf', 'email', 'cargo', 'nivel_acesso',
            'telefone', 'celular', 'cep', 'endereco', 'numero',
            'complemento', 'bairro', 'cidade', 'estado', 'salario', 'data_admissao'
        ]
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'rg': forms.TextInput(attrs={'class': 'form-control'}),
            'cpf': forms.TextInput(attrs={'class': 'form-control', 'data-mask': '000.000.000-00'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'cargo': forms.TextInput(attrs={'class': 'form-control'}),
            'nivel_acesso': forms.Select(
                choices=[
                    ('Administrador', 'Administrador'),
                    ('Usuario', 'Usuário'),
                ],
                attrs={'class': 'form-select'}
            ),
            'telefone': forms.TextInput(attrs={'class': 'form-control', 'data-mask': '(00) 0000-0000'}),
            'celular': forms.TextInput(attrs={'class': 'form-control', 'data-mask': '(00) 00000-0000'}),
            'cep': forms.TextInput(attrs={'class': 'form-control', 'id': 'cep', 'data-mask': '00000-000'}),
            'endereco': forms.TextInput(attrs={'class': 'form-control', 'id': 'endereco'}),
            'numero': forms.NumberInput(attrs={'class': 'form-control'}),
            'complemento': forms.TextInput(attrs={'class': 'form-control'}),
            'bairro': forms.TextInput(attrs={'class': 'form-control', 'id': 'bairro'}),
            'cidade': forms.TextInput(attrs={'class': 'form-control', 'id': 'cidade'}),
            'estado': forms.TextInput(attrs={'class': 'form-control', 'id': 'estado', 'maxlength': '2'}),
            'salario': forms.NumberInput(attrs={'class': 'form-control'}),
            'data_admissao': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),

        }


class FuncionarioSearchForm(forms.Form):
    """Search form for employees"""
    search = forms.CharField(
        label='Buscar',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nome, CPF ou E-mail...'
        })
    )


class FuncionarioCreateForm(FuncionarioForm):
    """Form usado para cadastrar um funcionário e criar as credenciais do usuário.

    Campos adicionais: username, password1, password2. Ao salvar, um objeto
    User é criado e associado ao Funcionario.
    """

    username = forms.CharField(
        label='Nome de Usuário',
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    password1 = forms.CharField(
        label='Senha',
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
    )
    password2 = forms.CharField(
        label='Confirmar Senha',
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if username and User.objects.filter(username=username).exists():
            raise forms.ValidationError('Este nome de usuário já está em uso.')
        return username

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')

        if password1 and password2 and password1 != password2:
            self.add_error('password2', 'As senhas informadas não conferem.')
            return cleaned_data

        # Do NOT run Django password strength validators here — accept any password
        return cleaned_data

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make telefone optional because the UI uses 'celular' primarily
        if 'telefone' in self.fields:
            self.fields['telefone'].required = False
        # Make address/contact fields optional as requested
        for f in ('cep', 'endereco', 'numero', 'bairro', 'cidade', 'estado', 'complemento', 'celular'):
            if f in self.fields:
                self.fields[f].required = False

    def save(self, commit=True):
        funcionario = super().save(commit=False)
        username = self.cleaned_data.get('username')
        password = self.cleaned_data.get('password1')

        user = User(
            username=username,
            email=funcionario.email,
            first_name=funcionario.nome,
            is_staff=funcionario.nivel_acesso == 'Administrador',
            is_active=True,
        )
        user.set_password(password)

        if commit:
            user.save()
            funcionario.user = user
            funcionario.save()
        else:
            funcionario.user = user

        return funcionario


class FuncionarioUpdateForm(FuncionarioForm):
    """Form usado para atualizar dados do funcionário e gerenciar usuário linkado.

    Se o funcionário não possuir usuário associado, o formulário pode criar
    um usuário com senha gerada automaticamente (mostrando a senha no retorno
    via attribute `generated_password`). Também permite atualizar o username
    quando houver usuário vinculado.
    """

    username = forms.CharField(
        label='Nome de Usuário',
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        user = getattr(self.instance, 'user', None)
        if user:
            self.fields['username'].initial = user.username

    def clean_username(self):
        username = self.cleaned_data.get('username')
        user = getattr(self.instance, 'user', None)
        existing = User.objects.filter(username=username)
        if user:
            existing = existing.exclude(pk=user.pk)
        if username and existing.exists():
            raise forms.ValidationError('Este nome de usuário já está em uso.')
        return username

    def save(self, commit=True):
        funcionario = super().save(commit=False)
        username = self.cleaned_data.get('username')

        user = getattr(funcionario, 'user', None)
        generated_password = None

        if user is None and username:
            # cria um usuário com senha aleatória se username informado
            generated_password = User.objects.make_random_password(length=12)
            user = User(
                username=username,
                email=funcionario.email,
                first_name=funcionario.nome,
                is_staff=funcionario.nivel_acesso == 'Administrador',
                is_active=True,
            )
            user.set_password(generated_password)
        elif user is not None and username:
            user.username = username
            user.email = funcionario.email
            user.first_name = funcionario.nome
            user.is_staff = funcionario.nivel_acesso == 'Administrador'

        if commit:
            if user is not None:
                user.save()
                funcionario.user = user
            funcionario.save()
        else:
            funcionario.user = user

        self.generated_password = generated_password
        return funcionario

class UserRegisterForm(UserCreationForm):
    full_name = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Digite seu nome completo'
        })
    )
    username = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Escolha um nome de usuário'
        })
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Digite seu e-mail'
        })
    )
    password1 = forms.CharField(
        label='Senha',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Digite sua senha'
        }),
        help_text=password_validators_help_text_html(),
    )
    password2 = forms.CharField(
        label='Confirmar Senha',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirme sua senha'
        })
    )

    class Meta:
        model = User
        fields = ['full_name', 'username', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['full_name'].split()[0]
        user.last_name = " ".join(self.cleaned_data['full_name'].split()[1:])

        user.set_password(self.cleaned_data['password1'])
        
        if commit:
            user.save()
        return user
