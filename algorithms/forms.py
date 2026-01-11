from django import forms


class GraphInputForm(forms.Form):
    vertices = forms.CharField(
        label='Вершины',
        widget=forms.TextInput(attrs={'placeholder': '1,2,3,4,5'}),
        help_text='Введите вершины через запятую'
    )

    edges = forms.CharField(
        label='Рёбра',
        widget=forms.Textarea(attrs={
            'rows': 5,
            'placeholder': '1,2,5\n2,3,3\n3,4,7\n...'
        }),
        help_text='Каждая строка: начальная_вершина,конечная_вершина,вес'
    )

    directed = forms.BooleanField(
        label='Ориентированный граф',
        required=False,
        initial=True
    )


class DFSForm(forms.Form):
    start_vertex = forms.CharField(
        label='Стартовая вершина',
        required=False,
        widget=forms.TextInput(attrs={'placeholder': '1'})
    )


class FordBellmanForm(forms.Form):
    start_vertex = forms.CharField(
        label='Начальная вершина',
        widget=forms.TextInput(attrs={'placeholder': '1'}),
        required=True
    )


class PushRelabelForm(forms.Form):
    source = forms.IntegerField(
        label='Исток',
        min_value=0,
        initial=0
    )
    sink = forms.IntegerField(
        label='Сток',
        min_value=0,
        initial=1
    )