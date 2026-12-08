# convert-user

Converte uma lista de e-mails (TXT ou CSV) para o formato de importação de grupos, compatível com o arquivo group_template.csv. 【1-eea5f2】【2-bbe384】

---

## Uso

```bash
python3 converter_usuarios.py ENTRADA SAIDA [opções]
```

### Parâmetros obrigatórios

| Parâmetro | Descrição |
|-----------|-----------|
| ENTRADA | Arquivo TXT ou CSV contendo os usuários |
| SAIDA | Nome do arquivo CSV de saída |

### Opções

```text
-h, --help
    Exibe a ajuda

--split N
    Divide a saída em arquivos de N registros

--debug
    Exibe informações detalhadas do processamento
```

---

## Exemplo

```bash
python3 converter_usuarios.py \
    ./input_teste_100.csv \
    ./output.csv \
    --debug \
    --split 25
```

---

## Modo Debug

Exemplo de saída:

```text
Encoding detectado: utf-8
Delimitador detectado: ,

[debug] Detectado arquivo sem cabeçalho (lista simples de e-mails)

[debug] email lido: bob.silva@teste.com
[debug] email lido: maria.souza@teste.com
[debug] email lido: joao.oliveira@teste.com
[debug] email lido: ana.santos@teste.com
[debug] email lido: carlos.pereira@teste.com

...

Total de e-mails lidos: 100
```

Exemplo utilizando o arquivo input_teste_100.csv. 【3-7e1e0d】

---

## Split

Entrada:

```text
100 usuários
```

Comando:

```bash
python3 converter_usuarios.py \
    ./input_teste_100.csv \
    ./output.csv \
    --split 25
```

Saída:

```text
Arquivo gerado: ./output_1.csv (25 linhas)
Arquivo gerado: ./output_2.csv (25 linhas)
Arquivo gerado: ./output_3.csv (25 linhas)
Arquivo gerado: ./output_4.csv (25 linhas)

Total de e-mails distribuídos em 4 arquivos: 100
```

---

## Formato de Entrada

### TXT

```text
bob.silva@teste.com
maria.souza@teste.com
joao.oliveira@teste.com
```

### CSV

O script detecta automaticamente colunas chamadas:

```text
email
e-mail
mail
smtp
userprincipalname
```

Exemplo:

```csv
email
bob.silva@teste.com
maria.souza@teste.com
```

---

## Formato de Saída

O arquivo gerado segue exatamente o modelo de group_template.csv. 【1-eea5f2】

```csv
First Name,Last Name,Email,Position
Bob,Silva,bob.silva@teste.com,Systems Administrator
Maria,Souza,maria.souza@teste.com,Systems Administrator
```

---

## Conversão de Nome

O script utiliza o conteúdo anterior ao caractere @.

Exemplo:

```text
joao.carlos.santos@empresa.com
```

Gera:

```text
First Name: Joao
Last Name: Carlos Santos
```

Separadores suportados:

```text
.
_
-
```

Exemplos válidos:

```text
joao.silva@empresa.com
joao_silva@empresa.com
joao-silva@empresa.com
```

---

## Exemplos de Uso

### Arquivo único

```bash
python3 converter_usuarios.py usuarios.csv grupos.csv
```

### Divisão em 25 registros

```bash
python3 converter_usuarios.py usuarios.csv grupos.csv --split 25
```

### Divisão em 100 registros

```bash
python3 converter_usuarios.py usuarios.csv grupos.csv --split 100
```

### Divisão em 500 registros

```bash
python3 converter_usuarios.py usuarios.csv grupos.csv --split 500
```

---

## Tratamento de Erros

Arquivo inexistente:

```text
Arquivo não encontrado: usuarios.csv
```

Nenhum e-mail encontrado:

```text
Nenhum e-mail encontrado.
```

CSV sem coluna de e-mail:

```text
Coluna de e-mail não encontrada.
```

---

## Arquivos Gerados

Sem split:

```text
output.csv
```

Com split:

```text
output_1.csv
output_2.csv
output_3.csv
...
```

---

## Casos de Uso

- Importação de membros em grupos Microsoft 365
- Criação massiva de grupos
- Provisionamento de usuários
- Migração de diretórios
- Integração IAM
- Automação de onboarding

---
