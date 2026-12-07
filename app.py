import os
import json
import uuid
from datetime import datetime
from flask import Flask, jsonify, request, render_template_string

"""
Módulo principal da aplicação Flask para gerenciamento de pacientes,
fila de atendimento e histórico clínico.
"""
app = Flask(__name__)

ARQUIVO_DADOS = "dados.json"

# ==========================================
# FUNÇÕES DE PERSISTÊNCIA (Ler e Salvar JSON)
# ==========================================
def carregar_dados():
    """
    Carrega os dados da aplicação armazenados em um arquivo JSON local.

    Verifica se o arquivo de persistência existe. Caso não exista ou ocorra 
    qualquer erro de leitura/decodificação, retorna uma estrutura padrão 
    inicializada com listas vazias para pacientes, fila e histórico.

    Retorna:
        dict: Um dicionário contendo as chaves 'pacientes', 'fila' e 'historico'.
    """
    if not os.path.exists(ARQUIVO_DADOS):
        return {"pacientes": [], "fila": [], "historico": []}
    try:
        with open(ARQUIVO_DADOS, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"pacientes": [], "fila": [], "historico": []}

def salvar_dados(dados):
    """
    Salva o estado atual da aplicação em um arquivo JSON local.

    Serializa o dicionário de dados fornecido para o arquivo configurado,
    garantindo a codificação UTF-8 e uma indentação de 2 espaços para legibilidade.

    Parâmetros:
        dados (dict): O dicionário contendo o estado atualizado da aplicação 
                      ('pacientes', 'fila' e 'historico').
    """
    with open(ARQUIVO_DADOS, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)

# ==========================================
# FRONTEND (HTML + CSS + JS EMBUTIDOS)
# ==========================================
# O 'r' antes das aspas evita o aviso de "invalid escape sequence"

HTML_PAGINA = r"""

<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Clínica Vida+</title>
  <style>
    :root{--primary:#0d6efd;--primary-dark:#0a58ca;--success:#198754;--danger:#dc3545;--warning:#ffc107;--bg:#f4f6f9;--card:#fff;--text:#212529;--muted:#6c757d;--border:#dee2e6;--shadow:0 2px 10px rgba(0,0,0,.08);--radius:12px;}
    *{box-sizing:border-box;margin:0;padding:0}
    body{font-family:'Segoe UI',sans-serif;background:var(--bg);color:var(--text);line-height:1.5;min-height:100vh;}
    header{background:linear-gradient(135deg,var(--primary),var(--primary-dark));color:#fff;padding:1.2rem 1.5rem;box-shadow:var(--shadow);position:sticky;top:0;z-index:100;}
    header h1{font-size:1.4rem;display:flex;align-items:center;gap:.6rem}
    header .sub{font-size:.85rem;opacity:.85;margin-top:.2rem}
    nav{display:flex;gap:.4rem;flex-wrap:wrap;padding:.8rem 1rem;background:var(--card);border-bottom:1px solid var(--border);position:sticky;top:66px;z-index:99;}
    nav button{border:1px solid var(--border);background:#fff;color:var(--text);padding:.55rem 1rem;border-radius:8px;cursor:pointer;font-size:.9rem;font-weight:500;transition:.2s;display:flex;align-items:center;gap:.4rem;}
    nav button:hover{background:#eef4ff;border-color:var(--primary)}
    nav button.active{background:var(--primary);color:#fff;border-color:var(--primary)}
    /* Padding-top de 6rem para o header não cobrir o formulário */
    main{max-width:1200px;margin:0 auto;padding:6rem 1rem 3rem}
    .tab{display:none;animation:fade .3s ease}
    .tab.active{display:block}
    @keyframes fade{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
    .card{background:var(--card);border-radius:var(--radius);box-shadow:var(--shadow);padding:1.4rem;margin-bottom:1.2rem;border:1px solid var(--border);}
    .card h2{font-size:1.15rem;margin-bottom:1rem;color:var(--primary-dark);border-bottom:2px solid var(--bg);padding-bottom:.6rem}
    .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:.9rem}
    .field{display:flex;flex-direction:column;gap:.3rem}
    .field label{font-size:.8rem;font-weight:600;color:var(--muted);text-transform:uppercase;}
    input,select{padding:.6rem .8rem;border:1px solid var(--border);border-radius:8px;font-size:.95rem;width:100%;}
    input:focus,select:focus{outline:none;border-color:var(--primary)}
    input[readonly]{background:#f1f3f5;color:var(--muted)}
    .btn{border:none;padding:.65rem 1.2rem;border-radius:8px;cursor:pointer;font-size:.9rem;font-weight:600;transition:.2s;display:inline-flex;align-items:center;gap:.4rem;}
    .btn-primary{background:var(--primary);color:#fff}
    .btn-success{background:var(--success);color:#fff}
    .btn-danger{background:var(--danger);color:#fff}
    .btn-outline{background:#fff;border:1px solid var(--border);color:var(--text)}
    .btn-sm{padding:.4rem .7rem;font-size:.8rem}
    .actions{display:flex;gap:.5rem;flex-wrap:wrap;margin-top:1rem}
    table{width:100%;border-collapse:collapse;font-size:.9rem}
    th,td{padding:.65rem .6rem;text-align:left;border-bottom:1px solid var(--border);vertical-align:middle}
    th{background:var(--bg);font-size:.75rem;text-transform:uppercase;color:var(--muted)}
    tbody tr:hover{background:#f8faff}
    .table-wrap{overflow-x:auto;border-radius:8px;border:1px solid var(--border)}
    .badge{display:inline-block;padding:.2rem .6rem;border-radius:20px;font-size:.75rem;font-weight:600;}
    .badge-ok{background:#d1e7dd;color:#0f5132}.badge-warn{background:#fff3cd;color:#664d03}.badge-danger{background:#f8d7da;color:#842029}.badge-info{background:#cff4fc;color:#055160}
    .stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:.8rem;margin-bottom:1rem}
    .stat{background:#fff;border:1px solid var(--border);border-radius:10px;padding:1rem;text-align:center;}
    .stat .label{font-size:.72rem;text-transform:uppercase;color:var(--muted);font-weight:600}
    .stat .value{font-size:1.5rem;font-weight:700;color:var(--primary-dark);margin-top:.3rem}
    .fifo-list{list-style:none;display:flex;flex-direction:column;gap:.6rem}
    .fifo-item{display:flex;align-items:center;gap:.8rem;padding:.8rem 1rem;background:#fff;border:1px solid var(--border);border-radius:10px;}
    .fifo-item.next{border-color:var(--success);background:#f0fff5}
    .fifo-item .pos{width:32px;height:32px;border-radius:50%;background:var(--primary);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700;}
    .fifo-item.next .pos{background:var(--success)}
    .fifo-item .info{flex:1}.fifo-item .info strong{display:block;font-size:.95rem}.fifo-item .info span{font-size:.8rem;color:var(--muted)}
    .empty{text-align:center;padding:2rem;color:var(--muted)}
    .toast{position:fixed;bottom:1.5rem;right:1.5rem;background:#212529;color:#fff;padding:.8rem 1.2rem;border-radius:10px;opacity:0;transition:.3s;pointer-events:none;z-index:1000;}
    .toast.show{opacity:1;transform:translateY(0)}.toast.success{background:var(--success)}.toast.error{background:var(--danger)}
    .modal-overlay{position:fixed;inset:0;background:rgba(0,0,0,.5);z-index:200;display:none;align-items:center;justify-content:center;}
    .modal-overlay.show{display:flex}
    .modal{background:#fff;border-radius:var(--radius);padding:1.5rem;max-width:400px;width:100%;}
    .modal h3{margin-bottom:1rem;color:var(--danger)}
    .muted{color:var(--muted);font-size:.85rem}
    .flex-between{display:flex;justify-content:space-between;align-items:center;}
    .search-bar{display:flex;gap:.5rem;margin-bottom:1rem}
    .history-item{border-left:3px solid var(--primary);padding:.6rem .9rem;background:#f8faff;border-radius:0 8px 8px 0;margin-bottom:.6rem;}
    .history-item .when{font-size:.75rem;color:var(--muted)}
    @media(max-width:640px){nav{overflow-x:auto;flex-wrap:nowrap} nav button{white-space:nowrap}}
  </style>
</head>
<body>

<header>
  <h1>🏥 Clínica Vida+ <span style="font-size:.8rem;font-weight:400;opacity:.8">· Sistema de Gestão de Saúde</span></h1>
  <div class="sub">Cadastro · Fila de Espera · Histórico · Estatísticas </div>
</header>

<nav id="nav">
  <button data-tab="pacientes" class="active">👤 Pacientes</button>
  <button data-tab="fila">📋 Fila de Espera</button>
  <button data-tab="historico">📜 Histórico</button>
  <button data-tab="estatisticas">📊 Estatísticas</button>
</nav>

<main>
  <section id="tab-pacientes" class="tab active">
    <div class="card">
      <h2 id="form-title">➕ Cadastrar Paciente</h2>
      <form id="form-paciente">
        <input type="hidden" id="edit-id">
        <div class="grid">
          <div class="field"><label>Nome *</label><input type="text" id="nome" required></div>
          <div class="field"><label>Idade *</label><input type="number" id="idade" required></div>
          <div class="field"><label>Telefone *</label><input type="text" id="telefone" required></div>
          <div class="field"><label>CEP</label><input type="text" id="cep" maxlength="9"></div>
          <div class="field" style="grid-column:1/-1"><label>Endereço</label><input type="text" id="endereco" readonly></div>
          <div class="field"><label>Número *</label><input type="text" id="numero" required></div>
          <div class="field"><label>Complemento</label><input type="text" id="complemento"></div>
          <div class="field"><label>Altura (m) *</label><input type="number" id="altura" step="0.01" required></div>
          <div class="field"><label>Peso (kg) *</label><input type="number" id="peso" step="0.1" required></div>
          <div class="field"><label>IMC</label><input type="text" id="imc" readonly></div>
          <div class="field"><label>Classificação</label><input type="text" id="imc-class" readonly></div>
        </div>
        <div class="actions">
          <button type="submit" class="btn btn-success" id="btn-salvar">💾 Salvar</button>
          <button type="button" class="btn btn-outline" id="btn-cancelar" style="display:none">✖ Cancelar</button>
        </div>
      </form>
    </div>
    <div class="card">
      <div class="flex-between"><h2 style="border:none">📋 Pacientes Cadastrados</h2><span class="muted" id="count-pacientes"></span></div>
      <div class="search-bar"><input type="text" id="busca" placeholder="🔍 Buscar por nome..."><button class="btn btn-outline" id="btn-limpar-busca">Limpar</button></div>
      <div class="table-wrap">
        <table><thead><tr><th>Nome</th><th>Idade</th><th>Telefone</th><th>Endereço</th><th>IMC</th><th>Ações</th></tr></thead><tbody id="tbody-pacientes"></tbody></table>
      </div>
      <div id="empty-pacientes" class="empty" style="display:none">Nenhum paciente cadastrado.</div>
    </div>
  </section>

  <section id="tab-fila" class="tab">
    <div class="card">
      <h2>📋 Fila de Espera (FIFO)</h2>
      <div class="grid">
        <div class="field"><label>Paciente</label><select id="fila-select"><option value="">— Selecione —</option></select></div>
        <div class="field"><label>Tipo</label><select id="fila-tipo"><option>Consulta Normal</option><option>Emergência</option><option>Exame</option></select></div>
        <div class="field"><label>&nbsp;</label><button class="btn btn-primary" id="btn-enfileirar">➕ Adicionar</button></div>
      </div>
    </div>
    <div class="card">
      <div class="flex-between"><h2 style="border:none">👥 Na Fila</h2><span class="muted" id="count-fila"></span></div>
      <ul class="fifo-list" id="fila-lista"></ul>
      <div id="empty-fila" class="empty" style="display:none">Fila vazia.</div>
      <div class="actions">
        <button class="btn btn-success" id="btn-atender">✅ Atender Próximo</button>
        <button class="btn btn-danger" id="btn-limpar-fila">🗑️ Limpar Fila</button>
      </div>
    </div>
  </section>

  <section id="tab-historico" class="tab">
    <div class="card">
      <div class="flex-between"><h2 style="border:none">📜 Histórico</h2><button class="btn btn-outline" id="btn-limpar-hist">🗑️ Limpar</button></div>
      <div class="search-bar" style="margin-top:1rem"><input type="text" id="busca-hist" placeholder="🔍 Buscar..."></div>
      <div id="hist-lista"></div><div id="empty-hist" class="empty" style="display:none">Sem atendimentos.</div>
    </div>
  </section>

  <section id="tab-estatisticas" class="tab">
    <div class="stats">
      <div class="stat"><div class="label">Total</div><div class="value" id="st-total">0</div></div>
      <div class="stat"><div class="label">Idade Média</div><div class="value" id="st-media">—</div></div>
      <div class="stat"><div class="label">Mais Novo</div><div class="value" id="st-novo" style="font-size:1rem">—</div></div>
      <div class="stat"><div class="label">Mais Velho</div><div class="value" id="st-velho" style="font-size:1rem">—</div></div>
      <div class="stat"><div class="label">Na Fila</div><div class="value" id="st-fila">0</div></div>
      <div class="stat"><div class="label">Atendimentos</div><div class="value" id="st-atend">0</div></div>
    </div>
  </section>
</main>

<div class="toast" id="toast"></div>
<div class="modal-overlay" id="modal-confirm">
  <div class="modal"><h3>⚠️ Confirmar</h3><p id="modal-msg">Tem certeza?</p>
    <div class="actions"><button class="btn btn-outline" id="modal-cancel">Cancelar</button><button class="btn btn-danger" id="modal-ok">Sim</button></div>
  </div>
</div>

<script>
const API = '/api';
let pacientes = [], fila = [], historico = [];

function toast(msg, type='info') { const t = document.getElementById('toast'); t.textContent = msg; t.className = 'toast show ' + type; setTimeout(()=> t.classList.remove('show'), 3000); }
function esc(s) { return String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
function fmtDate(iso) { return iso ? new Date(iso).toLocaleString('pt-BR') : '—'; }
async function api(path, opts={}) {
  const res = await fetch(API + path, { headers: {'Content-Type': 'application/json'}, ...opts });
  const data = await res.json().catch(()=>({}));
  if (!res.ok) throw new Error(data.erro || 'Erro na requisição');
  return data;
}

document.getElementById('nav').addEventListener('click', e => {
  const btn = e.target.closest('button[data-tab]'); if(!btn) return;
  document.querySelectorAll('#nav button').forEach(b => b.classList.remove('active')); btn.classList.add('active');
  document.querySelectorAll('.tab').forEach(t => t.classList.remove('active')); document.getElementById('tab-' + btn.dataset.tab).classList.add('active');
  if(btn.dataset.tab === 'estatisticas') carregarEstatisticas();
  if(btn.dataset.tab === 'historico') carregarHistorico();
  if(btn.dataset.tab === 'fila') carregarFila();
  if(btn.dataset.tab === 'pacientes') carregarPacientes();
});

document.getElementById('cep').addEventListener('blur', async () => {
  const cep = document.getElementById('cep').value.replace(/\D/g,'');
  if(cep.length !== 8) return;
  document.getElementById('endereco').value = 'Buscando...';
  try {
    const res = await fetch(`https://viacep.com.br/ws/${cep}/json/`); const data = await res.json();
    document.getElementById('endereco').value = data.erro ? '' : `${data.logradouro}, ${data.bairro} — ${data.localidade}/${data.uf}`;
  } catch { document.getElementById('endereco').value = ''; }
});

['altura', 'peso'].forEach(id => document.getElementById(id).addEventListener('input', () => {
  const a = parseFloat(document.getElementById('altura').value), p = parseFloat(document.getElementById('peso').value);
  if(!a || !p) return;
  const imc = p / (a*a);
  document.getElementById('imc').value = imc.toFixed(2).replace('.',',');
  let c = imc < 18.5 ? 'Abaixo' : imc < 25 ? 'Normal' : imc < 30 ? 'Sobrepeso' : 'Obesidade';
  document.getElementById('imc-class').value = c;
}));

const form = document.getElementById('form-paciente');
form.addEventListener('submit', async e => {
  e.preventDefault();
  const payload = {
    nome: document.getElementById('nome').value, idade: document.getElementById('idade').value,
    telefone: document.getElementById('telefone').value, cep: document.getElementById('cep').value,
    endereco: document.getElementById('endereco').value, numero: document.getElementById('numero').value,
    complemento: document.getElementById('complemento').value, altura: document.getElementById('altura').value,
    peso: document.getElementById('peso').value
  };
  try {
    const id = document.getElementById('edit-id').value;
    if(id) await api('/pacientes/'+id, { method: 'PUT', body: JSON.stringify(payload) });
    else await api('/pacientes', { method: 'POST', body: JSON.stringify(payload) });
    toast('Salvo com sucesso!', 'success'); form.reset(); document.getElementById('edit-id').value='';
    document.getElementById('btn-cancelar').style.display='none';
    
    await carregarPacientes(); 
    await carregarEstatisticas();
    await atualizarSelectFila();
  } catch(err) { toast(err.message, 'error'); }
});

async function carregarPacientes() {
  try { pacientes = await api('/pacientes?q=' + encodeURIComponent(document.getElementById('busca').value)); } catch(e) { return toast(e.message, 'error'); }
  document.getElementById('count-pacientes').textContent = `${pacientes.length} paciente(s)`;
  document.getElementById('empty-pacientes').style.display = pacientes.length ? 'none' : 'block';
  document.getElementById('tbody-pacientes').innerHTML = pacientes.map(p => `
    <tr><td>${esc(p.nome)}</td><td>${p.idade}</td><td>${esc(p.telefone)}</td>
    <td>${esc(p.endereco)} ${p.numero ? 'Nº '+p.numero : ''}</td><td>${p.imc || '—'}</td>
    <td><button class="btn btn-outline btn-sm" onclick="editarPaciente('${p.id}')">✏️</button>
    <button class="btn btn-danger btn-sm" onclick="excluirPaciente('${p.id}')">🗑️</button></td></tr>
  `).join('');
}

window.editarPaciente = id => {
  const p = pacientes.find(x => x.id === id); if(!p) return;
  document.getElementById('edit-id').value = p.id; document.getElementById('nome').value = p.nome;
  document.getElementById('idade').value = p.idade; document.getElementById('telefone').value = p.telefone;
  document.getElementById('cep').value = p.cep; document.getElementById('endereco').value = p.endereco;
  document.getElementById('numero').value = p.numero; document.getElementById('complemento').value = p.complemento;
  document.getElementById('altura').value = p.altura; document.getElementById('peso').value = p.peso;
  document.getElementById('imc').value = p.imc; document.getElementById('imc-class').value = p.imc_class;
  document.getElementById('btn-cancelar').style.display='inline-flex'; window.scrollTo(0,0);
};

window.excluirPaciente = async id => {
  if(!confirm('Excluir paciente?')) return;
  try {
    await api('/pacientes/'+id, {method:'DELETE'}); 
    toast('Excluído'); 
    await carregarPacientes(); 
    await carregarEstatisticas();
    await atualizarSelectFila();
  } catch(e) { toast(e.message,'error'); }
};

async function carregarEstatisticas() {
  try {
    const s = await api('/estatisticas');
    document.getElementById('st-total').textContent = s.total; 
    document.getElementById('st-media').textContent = s.media;
    document.getElementById('st-novo').textContent = s.mais_novo; 
    document.getElementById('st-velho').textContent = s.mais_velho;
    document.getElementById('st-fila').textContent = s.fila; 
    document.getElementById('st-atend').textContent = s.historico;
  } catch(e) { toast(e.message, 'error'); }
}

async function atualizarSelectFila() {
  try {
    const lista = await api('/pacientes');
    document.getElementById('fila-select').innerHTML = '<option value="">— Selecione —</option>' + 
      lista.map(p => `<option value="${p.id}">${esc(p.nome)}</option>`).join('');
  } catch(e) { toast(e.message, 'error'); }
}

async function carregarFila() {
  try { fila = await api('/fila'); } catch(e) { return toast(e.message, 'error'); }
  document.getElementById('fila-lista').innerHTML = fila.map((f,i)=>`<li class="fifo-item ${i===0?'next':''}"><div class="pos">${i+1}</div><div class="info"><strong>${esc(f.nome)} (${f.idade})</strong><span>${esc(f.tipo)}</span></div></li>`).join('');
  document.getElementById('count-fila').textContent = `${fila.length} na fila`;
  document.getElementById('empty-fila').style.display = fila.length ? 'none' : 'block';
}

document.getElementById('btn-enfileirar').onclick = async () => {
  const p = document.getElementById('fila-select').value; if(!p) return toast('Selecione um paciente', 'error');
  try { 
    await api('/fila', {method:'POST', body: JSON.stringify({paciente_id: p, tipo: document.getElementById('fila-tipo').value})}); 
    toast('Adicionado'); 
    await carregarFila(); 
    await carregarEstatisticas(); 
  } catch(e) { toast(e.message,'error'); }
};

document.getElementById('btn-atender').onclick = async () => {
  try { 
    await api('/fila/atender', {method:'POST'}); 
    toast('Atendido!'); 
    await carregarFila(); 
    await carregarHistorico(); 
    await carregarEstatisticas(); 
  } catch(e) { toast(e.message,'error'); }
};

document.getElementById('btn-limpar-fila').onclick = async () => {
  if(!confirm('Limpar fila?')) return; 
  try {
    await api('/fila', {method:'DELETE'}); 
    await carregarFila(); 
    await carregarEstatisticas();
  } catch(e) { toast(e.message,'error'); }
};

async function carregarHistorico() {
  try { historico = await api('/historico?q=' + encodeURIComponent(document.getElementById('busca-hist').value)); } catch(e) { return toast(e.message, 'error'); }
  document.getElementById('hist-lista').innerHTML = historico.map(h=>`<div class="history-item"><strong>${esc(h.nome)}</strong> - ${esc(h.tipo)} <div class="when">Atendido: ${fmtDate(h.atendido_em)}</div></div>`).join('');
  document.getElementById('empty-hist').style.display = historico.length ? 'none' : 'block';
}

document.getElementById('btn-limpar-hist').onclick = async () => {
  if(!confirm('Limpar histórico?')) return; 
  try {
    await api('/historico', {method:'DELETE'}); 
    await carregarHistorico(); 
    await carregarEstatisticas();
  } catch(e) { toast(e.message,'error'); }
};

document.getElementById('busca').addEventListener('input', carregarPacientes);
document.getElementById('busca-hist').addEventListener('input', carregarHistorico);
document.getElementById('btn-cancelar').onclick = () => { form.reset(); document.getElementById('edit-id').value=''; document.getElementById('btn-cancelar').style.display='none'; };
document.getElementById('btn-limpar-busca').onclick = () => { document.getElementById('busca').value=''; carregarPacientes(); };

async function init() {
  await carregarPacientes(); 
  await carregarEstatisticas();
  await atualizarSelectFila();
  await carregarFila(); 
  await carregarHistorico();
}
init();
</script>
</body>
</html>
"""

# ==========================================
# ROTAS DA API (Lendo e gravando no JSON)
# ==========================================
@app.route("/")
def home():
    """
    Renderiza a página principal da aplicação a partir de uma string HTML.

    Retorna:
        str: O conteúdo HTML renderizado para o cliente.
    """
    return render_template_string(HTML_PAGINA)

@app.get("/api/pacientes")
def listar_pacientes():
    """
    Lista todos os pacientes cadastrados, permitindo filtragem opcional por nome.

    Parâmetros de Query (Query String):
        q (str, opcional): Termo de busca para filtrar pacientes pelo nome (case-insensitive).

    Retorna:
        Response: Objeto JSON contendo a lista de pacientes filtrada ou completa.
    """
    dados = carregar_dados()
    q = request.args.get("q", "").lower()
    lista = [p for p in dados["pacientes"] if q in p["nome"].lower()] if q else dados["pacientes"]
    return jsonify(lista)

@app.post("/api/pacientes")
def criar_paciente():
    """
    Cadastra um novo paciente no sistema.

    Recebe os dados via JSON, gera um identificador único universal (UUID), 
    converte os campos numéricos, calcula o Índice de Massa Corporal (IMC) 
    e sua respectiva classificação nutricional, salva os dados e retorna o objeto criado.

    Retorna:
        Response: Objeto JSON do paciente recém-criado com o código HTTP 201 (Created).
    """
    dados = carregar_dados()
    novo = request.json
    novo["id"] = str(uuid.uuid4())
    
    # Forçando a conversão para números
    novo["idade"] = int(float(novo["idade"]))
    novo["altura"] = float(novo["altura"])
    novo["peso"] = float(novo["peso"])
    
    imc = novo["peso"] / (novo["altura"] ** 2)
    novo["imc"] = round(imc, 2)
    novo["imc_class"] = "Abaixo" if imc < 18.5 else "Normal" if imc < 25 else "Sobrepeso" if imc < 30 else "Obesidade"
    
    dados["pacientes"].append(novo)
    salvar_dados(dados)
    return jsonify(novo), 201

@app.put("/api/pacientes/<pid>")
def editar_paciente(pid):
    """
    Atualiza as informações de um paciente existente no sistema.

    Esta rota processa uma requisição PUT para o ID especificado, convertendo
    os campos numéricos (idade, altura, peso), recalculando o Índice de Massa
    Corporal (IMC) e sua respectiva classificação nutricional, e persistindo
    as alterações no armazenamento de dados.

    Parâmetros:
        pid (str): Identificador único do paciente passado na URL.

    Retorna:
        Response: Objeto JSON contendo os dados atualizados do paciente (código 200)
                  ou uma mensagem de erro caso o registro não seja encontrado (código 404).
    """
    dados = carregar_dados()
    for i, p in enumerate(dados["pacientes"]):
        if p["id"] == pid:
            atualizado = request.json
            atualizado["id"] = pid
            
            # Forçando a conversão para números
            atualizado["idade"] = int(float(atualizado["idade"]))
            atualizado["altura"] = float(atualizado["altura"])
            atualizado["peso"] = float(atualizado["peso"])
            
            imc = atualizado["peso"] / (atualizado["altura"] ** 2)
            atualizado["imc"] = round(imc, 2)
            atualizado["imc_class"] = "Abaixo" if imc < 18.5 else "Normal" if imc < 25 else "Sobrepeso" if imc < 30 else "Obesidade"
            
            dados["pacientes"][i] = atualizado
            salvar_dados(dados)
            return jsonify(atualizado)
    return jsonify({"erro": "Não encontrado"}), 404

@app.delete("/api/pacientes/<pid>")
def excluir_paciente(pid):
    """
    Remove um paciente do sistema pelo ID e o retira de eventuais filas ativas.

    Parâmetros:
        pid (str): Identificador único do paciente.

    Retorna:
        Response: Objeto JSON confirmando a exclusão ({ "ok": True }).
    """
    dados = carregar_dados()
    dados["pacientes"] = [p for p in dados["pacientes"] if p["id"] != pid]
    dados["fila"] = [f for f in dados["fila"] if f["paciente_id"] != pid]
    salvar_dados(dados)
    return jsonify({"ok": True})

@app.get("/api/fila")
def listar_fila():
    """
    Lista todos os pacientes atualmente aguardando na fila de atendimento.

    Retorna:
        Response: Objeto JSON contendo a lista de itens na fila.
    """
    return jsonify(carregar_dados()["fila"])

@app.post("/api/fila")
def enfileirar():
    """
    Adiciona um paciente à fila de espera com base no ID fornecido.

    Valida se o paciente existe e se já não se encontra na fila de espera antes
    de registrá-lo com o carimbo de data/hora atual.

    Retorna:
        Response: Objeto JSON confirmando a inclusão (código 201) ou uma 
                  mensagem de erro (códigos 400 ou 404).
    """
    dados = carregar_dados()
    req = request.json
    paciente = next((p for p in dados["pacientes"] if p["id"] == req["paciente_id"]), None)
    if not paciente: return jsonify({"erro": "Paciente não encontrado"}), 404
    if any(f["paciente_id"] == paciente["id"] for f in dados["fila"]): return jsonify({"erro": "Já está na fila"}), 400
    
    dados["fila"].append({"id": str(uuid.uuid4()), "paciente_id": paciente["id"], "nome": paciente["nome"], "idade": paciente["idade"], "tipo": req["tipo"], "entrada_em": datetime.now().isoformat()})
    salvar_dados(dados)
    return jsonify({"ok": True}), 201

@app.delete("/api/fila")
def limpar_fila():
    """
    Remove todos os registros da fila de atendimento atual.

    Retorna:
        Response: Objeto JSON confirmando a limpeza ({ "ok": True }).
    """
    dados = carregar_dados()
    dados["fila"] = []
    salvar_dados(dados)
    return jsonify({"ok": True})

@app.post("/api/fila/atender")
def atender():
    """
    Realiza o atendimento do próximo paciente na fila (lógica FIFO - First In, First Out).

    Remove o primeiro elemento da fila, adiciona o carimbo de horário de atendimento
    e o insere no topo do histórico de atendidos.

    Retorna:
        Response: Objeto JSON confirmando o atendimento com o nome do paciente,
                  ou um erro informando que a fila está vazia (código 400).
    """
    dados = carregar_dados()
    if not dados["fila"]: return jsonify({"erro": "Fila vazia"}), 400
    proximo = dados["fila"].pop(0) # FIFO
    proximo["atendido_em"] = datetime.now().isoformat()
    dados["historico"].insert(0, proximo)
    salvar_dados(dados)
    return jsonify({"ok": True, "nome": proximo["nome"]})

@app.get("/api/historico")
def listar_historico():
    """
    Lista o histórico de atendimentos realizados, com suporte a filtro opcional por nome.

    Parâmetros de Query (Query String):
        q (str, opcional): Termo de busca para filtrar o histórico pelo nome (case-insensitive).

    Retorna:
        Response: Objeto JSON contendo a lista do histórico filtrada ou completa.
    """
    dados = carregar_dados()
    q = request.args.get("q", "").lower()
    lista = [h for h in dados["historico"] if q in h["nome"].lower()] if q else dados["historico"]
    return jsonify(lista)

@app.delete("/api/historico")
def limpar_historico():
    """
    Limpa completamente o registro do histórico de atendimentos.

    Retorna:
        Response: Objeto JSON confirmando a limpeza ({ "ok": True }).
    """
    dados = carregar_dados()
    dados["historico"] = []
    salvar_dados(dados)
    return jsonify({"ok": True})

@app.get("/api/estatisticas")
def estatisticas():
    """
    Calcula e retorna métricas estatísticas gerais do sistema de saúde.

    Métricas calculadas:
        - Total de pacientes cadastrados.
        - Média de idade dos pacientes.
        - Nome do paciente mais novo e do mais velho.
        - Tamanho atual da fila e do histórico.

    Retorna:
        Response: Objeto JSON com as estatísticas consolidadas.
    """
    dados = carregar_dados()
    pacs = dados["pacientes"]
    total = len(pacs)
    # Força a idade a ser int na hora da soma
    media = round(sum(int(float(p["idade"])) for p in pacs) / total, 1) if total else 0
    novo = min(pacs, key=lambda x: int(float(x["idade"])))["nome"] if total else "—"
    velho = max(pacs, key=lambda x: int(float(x["idade"])))["nome"] if total else "—"
    return jsonify({"total": total, "media": media, "mais_novo": novo, "mais_velho": velho, "fila": len(dados["fila"]), "historico": len(dados["historico"])})

if __name__ == "__main__":
    app.run(debug=True, port=5000)