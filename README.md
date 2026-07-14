# convert-user

usage: converter_usuarios.py 
```
[-h] 
[--debug]: Modo verbose
[--split N]: Divide o arquivo em partes iguais
```

python3 converter_usuarios.py .\input_teste_100.csv .\output.csv --debug --split 
```
Encoding detectado: utf-8 | Delimitador: vírgula
[debug] Detectado arquivo sem cabeçalho (lista simples de e-mails).
[debug] email lido: 'bob.silva@teste.com'
[debug] email lido: 'maria.souza@teste.com'
[debug] email lido: 'joao.oliveira@teste.com'
[debug] email lido: 'ana.santos@teste.com'
[debug] email lido: 'carlos.pereira@teste.com'

Total de e-mails lidos: 100
Arquivo gerado: .\output_1.csv (25 linhas)
Arquivo gerado: .\output_2.csv (25 linhas)
Arquivo gerado: .\output_3.csv (25 linhas)
Arquivo gerado: .\output_4.csv (25 linhas)

Total de e-mails distribuídos em 4 arquivos: 10
```
