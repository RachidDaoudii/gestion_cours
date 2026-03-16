from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser, ProfilProfesseur, ProfilEleve, Matiere


class ConnexionForm(AuthenticationForm):
    username = forms.CharField(
        label='Nom d\'utilisateur',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom d\'utilisateur'})
    )
    password = forms.CharField(
        label='Mot de passe',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Mot de passe'})
    )


class InscriptionForm(UserCreationForm):
    first_name = forms.CharField(label='Prénom', max_length=30, required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(label='Nom', max_length=30, required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(label='Email', required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control'}))
    telephone = forms.CharField(label='Téléphone', max_length=20, required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'}))
    role = forms.ChoiceField(label='Je suis', choices=[('eleve', 'Élève'), ('professeur', 'Professeur')],
        widget=forms.Select(attrs={'class': 'form-select'}))
    password1 = forms.CharField(label='Mot de passe',
        widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    password2 = forms.CharField(label='Confirmer le mot de passe',
        widget=forms.PasswordInput(attrs={'class': 'form-control'}))

    class Meta:
        model = CustomUser
        fields = ['username', 'first_name', 'last_name', 'email', 'telephone', 'role', 'password1', 'password2']
        widgets = {'username': forms.TextInput(attrs={'class': 'form-control'})}

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.telephone = self.cleaned_data.get('telephone', '')
        user.role = self.cleaned_data['role']
        if commit:
            user.save()
            if user.role == 'professeur':
                ProfilProfesseur.objects.create(utilisateur=user)
            elif user.role == 'eleve':
                ProfilEleve.objects.create(utilisateur=user)
        return user


class ProfilUtilisateurForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'telephone', 'photo', 'date_naissance', 'adresse', 'bio']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control'}),
            'date_naissance': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'adresse': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }
        labels = {
            'first_name': 'Prénom', 'last_name': 'Nom', 'email': 'Email',
            'telephone': 'Téléphone', 'photo': 'Photo', 'date_naissance': 'Date de naissance',
            'adresse': 'Adresse', 'bio': 'Biographie',
        }


class ProfilProfesseurForm(forms.ModelForm):
    class Meta:
        model = ProfilProfesseur
        fields = ['matieres', 'niveaux', 'tarif_horaire', 'experience_annees', 'diplome', 'disponible']
        widgets = {
            'matieres': forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
            'niveaux': forms.Select(attrs={'class': 'form-select'}),
            'tarif_horaire': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.50'}),
            'experience_annees': forms.NumberInput(attrs={'class': 'form-control'}),
            'diplome': forms.TextInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'matieres': 'Matières enseignées', 'niveaux': 'Niveaux', 'tarif_horaire': 'Tarif horaire (€)',
            'experience_annees': 'Années d\'expérience', 'diplome': 'Diplôme', 'disponible': 'Disponible',
        }


class ProfilEleveForm(forms.ModelForm):
    class Meta:
        model = ProfilEleve
        fields = ['niveau', 'ecole', 'matieres_souhaitees', 'parent_nom', 'parent_telephone', 'parent_email', 'objectifs']
        widgets = {
            'niveau': forms.Select(attrs={'class': 'form-select'}),
            'ecole': forms.TextInput(attrs={'class': 'form-control'}),
            'matieres_souhaitees': forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
            'parent_nom': forms.TextInput(attrs={'class': 'form-control'}),
            'parent_telephone': forms.TextInput(attrs={'class': 'form-control'}),
            'parent_email': forms.EmailInput(attrs={'class': 'form-control'}),
            'objectifs': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        labels = {
            'niveau': 'Niveau scolaire', 'ecole': 'École / Établissement',
            'matieres_souhaitees': 'Matières souhaitées', 'parent_nom': 'Nom du parent/tuteur',
            'parent_telephone': 'Téléphone parent', 'parent_email': 'Email parent',
            'objectifs': 'Objectifs',
        }


class MatiereForm(forms.ModelForm):
    class Meta:
        model = Matiere
        fields = ['nom', 'description', 'icone', 'couleur']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'icone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '📚'}),
            'couleur': forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
        }
        labels = {'nom': 'Nom', 'description': 'Description', 'icone': 'Icône (emoji)', 'couleur': 'Couleur'}


class AdminUserForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['username', 'first_name', 'last_name', 'email', 'telephone', 'role', 'is_active']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control'}),
            'role': forms.Select(attrs={'class': 'form-select'}),
        }


class AdminCreateUserForm(UserCreationForm):
    first_name = forms.CharField(label='Prénom', max_length=30, required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(label='Nom', max_length=30, required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(label='Email', required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control'}))
    telephone = forms.CharField(label='Téléphone', max_length=20, required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'}))
    role = forms.ChoiceField(label='Rôle', choices=CustomUser.ROLE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}))
    password1 = forms.CharField(label='Mot de passe',
        widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    password2 = forms.CharField(label='Confirmer le mot de passe',
        widget=forms.PasswordInput(attrs={'class': 'form-control'}))

    class Meta:
        model = CustomUser
        fields = ['username', 'first_name', 'last_name', 'email', 'telephone', 'role', 'password1', 'password2']
        widgets = {'username': forms.TextInput(attrs={'class': 'form-control'})}
        labels = {'username': "Nom d'utilisateur"}

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.telephone = self.cleaned_data.get('telephone', '')
        user.role = self.cleaned_data['role']
        if commit:
            user.save()
            if user.role == 'professeur':
                ProfilProfesseur.objects.create(utilisateur=user)
            elif user.role == 'eleve':
                ProfilEleve.objects.create(utilisateur=user)
        return user
