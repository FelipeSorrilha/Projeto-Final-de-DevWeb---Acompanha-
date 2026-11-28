"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Button from "../components/ui/button";
import Input from "../components/ui/input";
import Card from "../components/ui/caixinha";
import Alerta from "../components/ui/alerta";
import { criarConta, login } from "../services/auth";
import { mensagemDeErro } from "../services/api";

const EMAIL_VALIDO = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;

export default function Landing() {
  const router = useRouter();
  const [modo, setModo] = useState<"entrar" | "criar">("entrar");
  const [nome, setNome] = useState("");
  const [email, setEmail] = useState("");
  const [senha, setSenha] = useState("");
  const [erroCampo, setErroCampo] = useState("");
  const [alertaErro, setAlertaErro] = useState(false);
  const [mensagemErro, setMensagemErro] = useState("");
  const [carregando, setCarregando] = useState(false);

  const criando = modo === "criar";

  function trocarModo() {
    setModo(criando ? "entrar" : "criar");
    setErroCampo("");
  }

  function validar(): string {
    if (criando && !nome.trim()) return "Informe o seu nome.";
    if (!email.trim() || !senha.trim()) return "Preencha e-mail e senha.";
    if (criando && !EMAIL_VALIDO.test(email.trim())) return "Informe um e-mail válido.";
    if (criando && senha.length < 8) return "A senha precisa ter pelo menos 8 caracteres.";
    return "";
  }

  async function enviar(e: React.FormEvent) {
    e.preventDefault();
    const problema = validar();
    if (problema) {
      setErroCampo(problema);
      return;
    }
    setErroCampo("");
    setCarregando(true);
    try {
      if (criando) await criarConta(nome.trim(), email.trim(), senha);
      else await login(email.trim(), senha);
      router.push("/turmas");
    } catch (err) {
      setMensagemErro(mensagemDeErro(err));
      setAlertaErro(true);
      setCarregando(false);
    }
  }

  return (
    <main className="flex min-h-screen flex-col items-center justify-center gap-6 p-6">
      <div className="text-center">
        <h1 className="text-4xl font-bold">Acompanha+</h1>
        <p className="mt-2 text-gray-600">
          Um jeito simples de ver o que cada aluno está aprendendo e precisa retomar.
        </p>
      </div>

      <Card className="w-full max-w-sm">
        <form onSubmit={enviar} className="flex flex-col gap-4">
          <h2 className="text-lg font-semibold">{criando ? "Criar conta" : "Entrar"}</h2>
          {criando && (
            <Input
              id="nome"
              label="Nome"
              value={nome}
              onChange={(e) => setNome(e.target.value)}
            />
          )}
          <Input
            id="email"
            label="E-mail"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />
          <Input
            id="senha"
            label={criando ? "Senha (mínimo de 8 caracteres)" : "Senha"}
            type="password"
            value={senha}
            onChange={(e) => setSenha(e.target.value)}
            erro={erroCampo}
          />
          <Button type="submit" carregando={carregando}>
            {criando ? "Criar conta" : "Entrar"}
          </Button>
          {carregando && (
            <p className="text-sm text-gray-500">
              Conectando ao servidor... a primeira vez pode levar até 1 minuto.
            </p>
          )}
          <button
            type="button"
            onClick={trocarModo}
            className="text-sm text-blue-700 underline"
          >
            {criando ? "Já tenho conta: entrar" : "Não tenho conta: criar uma"}
          </button>
        </form>
      </Card>

      <Alerta
        tipo="erro"
        mensagem={mensagemErro}
        visivel={alertaErro}
        onFechar={() => setAlertaErro(false)}
      />
    </main>
  );
}