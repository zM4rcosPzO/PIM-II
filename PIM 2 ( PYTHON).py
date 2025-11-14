import random
import string
import os
import csv

# -------------------- BANCO DE DADOS EM MEMÓRIA --------------------
alunos = {}        # ra → {nome, turma, email}
notas = {}         # ra → {materia → {N1, N2, Media}}


# -------------------- FUNÇÃO: GERAR RA --------------------
def gerar_ra():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=7))


# -------------------- FUNÇÃO: GERAR EMAIL --------------------
def gerar_email(nome):
    return nome.lower().replace(" ", ".") + "@aluno.com"


# -------------------- ARQUIVOS DE PERSISTÊNCIA --------------------
ARQ_ALUNOS = "alunos.csv"   # Nome,RA,Email,Turma
ARQ_NOTAS = "notas.csv"     # RA,Materia,N1,N2,Media


# -------------------- CARREGAR DADOS DOS CSVs (AO INICIAR) --------------------
def carregar_dados():
    # Carrega alunos
    if os.path.exists(ARQ_ALUNOS):
        with open(ARQ_ALUNOS, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                ra = row["RA"].strip().upper()
                alunos[ra] = {
                    "nome": row["Nome"].strip(),
                    "turma": row["Turma"].strip().upper(),
                    "email": row["Email"].strip()
                }

    # Carrega notas
    if os.path.exists(ARQ_NOTAS):
        with open(ARQ_NOTAS, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                ra = row["RA"].strip().upper()
                materia = row["Materia"].strip()
                try:
                    n1 = float(row["N1"])
                    n2 = float(row["N2"])
                    media = float(row["Media"])
                except:
                    continue

                if ra not in notas:
                    notas[ra] = {}
                notas[ra][materia] = {"N1": n1, "N2": n2, "Media": media}


# -------------------- SALVAR (APÊND) ALUNO NO CSV --------------------
def salvar_aluno_csv(ra, info):
    # cria arquivo com cabeçalho se não existir
    novo = not os.path.exists(ARQ_ALUNOS)
    with open(ARQ_ALUNOS, "a", newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if novo:
            writer.writerow(["Nome", "RA", "Email", "Turma"])
        writer.writerow([info["nome"], ra, info["email"], info["turma"]])


# -------------------- SALVAR (APÊND) NOTA NO CSV --------------------
def salvar_nota_csv(ra, materia, dados):
    novo = not os.path.exists(ARQ_NOTAS)
    with open(ARQ_NOTAS, "a", newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if novo:
            writer.writerow(["RA", "Materia", "N1", "N2", "Media"])
        writer.writerow([ra, materia, dados["N1"], dados["N2"], dados["Media"]])


# -------------------- SALVAR ARQUIVO GERAL TXT (opcional, sobrescreve) --------------------
def salvar_geral():
    with open("alunos_geral.txt", "w", encoding="utf-8") as f:
        for ra, info in alunos.items():
            f.write(f"Nome: {info['nome']}, RA: {ra}, Email: {info['email']}, Turma: {info['turma']}\n")
            if ra in notas:
                for materia, dados in notas[ra].items():
                    status = "APROVADO" if dados["Media"] >= 6 else "REPROVADO"
                    f.write(f"{materia}: {dados['N1']}, {dados['N2']}, {dados['Media']}, {status}\n")
            else:
                f.write("Sem notas cadastradas\n")
            f.write("\n")


# -------------------- SALVAR ARQUIVO POR MATÉRIA (sobrescreve) --------------------
def salvar_por_materia(materia):
    nome_arquivo = f"{materia.lower()}.txt"
    with open(nome_arquivo, "w", encoding="utf-8") as f:
        f.write("Nome,RA,Turma,N1,N2,Media,Status\n")
        for ra, materias in notas.items():
            if materia in materias:
                dados = materias[materia]
                info = alunos.get(ra, {"nome": "N/A", "turma": "N/A"})
                status = "APROVADO" if dados["Media"] >= 6 else "REPROVADO"
                f.write(f"{info['nome']},{ra},{info['turma']},"
                        f"{dados['N1']},{dados['N2']},{dados['Media']},{status}\n")


# -------------------- FUNÇÃO: CADASTRAR ALUNO --------------------
def cadastrar_aluno():
    print("\n----------- CADASTRAR ALUNO -----------")
    nome = input("Nome: ").strip()
    turma = input("Turma (8A, 8B, 9A, 9B): ").strip().upper()

    if turma not in ["8A", "8B", "9A", "9B"]:
        print("Turma inválida.")
        return

    ra = gerar_ra()
    email = gerar_email(nome)

    alunos[ra] = {"nome": nome, "turma": turma, "email": email}

    # salva apenas o novo aluno no CSV (apênd)
    salvar_aluno_csv(ra, alunos[ra])

    print(f"Aluno cadastrado!")
    print(f"RA: {ra}")
    print(f"Email: {email}")


# -------------------- FUNÇÃO: CADASTRAR NOTA --------------------
def cadastrar_nota():
    print("\n----------- CADASTRAR NOTAS -----------")
    ra = input("RA: ").strip().upper()

    if ra not in alunos:
        print("Aluno não encontrado.")
        return

    print("1 - Matematica")
    print("2 - Portugues")
    print("3 - Ciencias")
    print("4 - Historia")

    materias = {1: "Matematica", 2: "Portugues", 3: "Ciencias", 4: "Historia"}

    try:
        opc = int(input("Matéria: "))
        materia = materias[opc]
    except:
        print("Opção inválida.")
        return

    # verifica se já existe nota em memória
    if ra in notas and materia in notas[ra]:
        print("Nota já cadastrada! Use a opção ALTERAR NOTA.")
        return

    try:
        n1 = float(input("N1: "))
        n2 = float(input("N2: "))
    except:
        print("Nota inválida.")
        return

    if not (0 <= n1 <= 10 and 0 <= n2 <= 10):
        print("Notas precisam ser entre 0 e 10.")
        return

    media = (n1 + n2) / 2

    if ra not in notas:
        notas[ra] = {}

    notas[ra][materia] = {"N1": n1, "N2": n2, "Media": media}

    # salva só a nova nota no CSV (apênd)
    salvar_nota_csv(ra, materia, notas[ra][materia])

    # opcional: atualizar relatórios
    salvar_por_materia(materia)
    salvar_geral()

    print("Notas registradas com sucesso!")


# -------------------- FUNÇÃO: CONSULTAR BOLETIM --------------------
def consultar_boletim():
    print("\n----------- CONSULTAR BOLETIM -----------")
    ra = input("RA: ").strip().upper()

    if ra not in alunos:
        print("Aluno não encontrado.")
        return

    print("Dados do aluno:")
    print(alunos[ra])

    if ra not in notas:
        print("Sem notas cadastradas.")
        return

    print("Notas:")
    for materia, dados in notas[ra].items():
        print(materia, dados)


# -------------------- FUNÇÃO: ALTERAR NOTA --------------------
def alterar_nota():
    print("\n----------- ALTERAR NOTAS -----------")
    ra = input("RA: ").strip().upper()

    if ra not in notas:
        print("Este aluno não possui notas.")
        return

    materias = list(notas[ra].keys())
    for i, m in enumerate(materias, 1):
        print(f"{i} - {m}")

    try:
        materia = materias[int(input("Escolha: ")) - 1]
    except:
        print("Opção inválida.")
        return

    try:
        n1 = float(input("Nova N1: "))
        n2 = float(input("Nova N2: "))
    except:
        print("Nota inválida.")
        return

    if not (0 <= n1 <= 10 and 0 <= n2 <= 10):
        print("Notas inválidas.")
        return

    media = (n1 + n2) / 2
    notas[ra][materia] = {"N1": n1, "N2": n2, "Media": media}

    # Atualiza o arquivo de notas completo (sobrescreve notas.csv com o conteúdo em memória)
    # Isso garante consistência, pois editar uma linha específica em CSV é mais complexo.
    with open(ARQ_NOTAS, "w", newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["RA", "Materia", "N1", "N2", "Media"])
        for r, materias_dict in notas.items():
            for m, d in materias_dict.items():
                writer.writerow([r, m, d["N1"], d["N2"], d["Media"]])

    # atualiza relatórios opcionais
    salvar_por_materia(materia)
    salvar_geral()

    print("Nota alterada com sucesso!")


# -------------------- FUNÇÃO: PESQUISAR ALUNO --------------------
def pesquisar_aluno():
    print("\n----------- PESQUISAR ALUNO -----------")
    ra = input("RA: ").strip().upper()

    if ra in alunos:
        print("Dados do aluno:")
        print(alunos[ra])

        if ra in notas:
            print("Notas:")
            print(notas[ra])
        else:
            print("Sem notas cadastradas.")
    else:
        print("Aluno não encontrado.")


# -------------------- MENU PRINCIPAL --------------------
def menu():
    carregar_dados()  # carrega dados dos CSVs ao iniciar
    while True:
        print("\n======================================")
        print("           SISTEMA ESCOLAR")
        print("======================================")
        print("1 - Registrar aluno")
        print("2 - Cadastrar notas")
        print("3 - Consultar boletim")
        print("4 - Alterar nota")
        print("5 - Pesquisar aluno")
        print("6 - Sair")
        print("======================================")

        opc = input("Opção: ").strip()

        if opc == "1":
            cadastrar_aluno()
        elif opc == "2":
            cadastrar_nota()
        elif opc == "3":
            consultar_boletim()
        elif opc == "4":
            alterar_nota()
        elif opc == "5":
            pesquisar_aluno()
        elif opc == "6":
            print("Sistema encerrado.")
            break
        else:
            print("Opção inválida.")


# -------------------- EXECUTAR SISTEMA --------------------
if __name__ == "__main__":
    menu()