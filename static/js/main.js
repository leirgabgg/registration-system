// controle dos modais popup de login/register e feedback
const modal = document.getElementById('modal');
const modalBody = document.getElementById('modal-body');
const closeModalBtns = document.querySelectorAll('.modal-close');

function showModal(contentHtml){
  modalBody.innerHTML = contentHtml;
  modal.style.display = 'flex';
}

function hideModal(){ modal.style.display = 'none'; }

document.getElementById('btn-register')?.addEventListener('click', ()=>{
  showRegisterForm();
});
document.getElementById('btn-login')?.addEventListener('click', ()=>{
  showLoginForm();
});

document.getElementById('btn-register-hero')?.addEventListener('click', showRegisterForm);
document.getElementById('btn-login-hero')?.addEventListener('click', showLoginForm);

closeModalBtns.forEach(b=>b.addEventListener('click', hideModal));

function showRegisterForm(){
  showModal(`
    <h3>Cadastro</h3>
    <form id="register-form">
      <label>Nome: <input name="name" required></label>
      <label>Email: <input name="email" type="email" required></label>
      <label>Senha: <input name="password" type="password" required></label>
      <label>Data de Nasc: <input name="dob" type="date"></label>
      <label>Ocupação: 
        <select name="role" id="role-select">
          <option value="student">Aluno</option>
          <option value="professor">Professor</option>
          <option value="admin">Administração</option>
        </select>
      </label>
      <div id="extra-field">
        <!-- se aluno ou prof mostrar curso -->
        <label>Curso: 
          <select name="extra">
            <option>Desenvolvimento de Sistemas</option>
            <option>Enfermagem</option>
            <option>Estética</option>
            <option>Radiologia</option>
            <option>Marketing</option>
            <option>Administração</option>
            <option>Segurança do Trabalho</option>
          </select>
        </label>
      </div>
      <button type="submit">Cadastrar</button>
    </form>
  `);

  document.getElementById('role-select').addEventListener('change', (e)=>{
    // poderia trocar campos dinamicamente
  });

  document.getElementById('register-form').addEventListener('submit', async (ev)=>{
    ev.preventDefault();
    const fd = new FormData(ev.target);
    const payload = {
      name: fd.get('name'), email: fd.get('email'), password: fd.get('password'), dob: fd.get('dob'), role: fd.get('role'), extra: fd.get('extra')
    };
    const res = await fetch('/register',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
    const data = await res.json();
    if (data.status==='ok'){
      alert('Registrado com sucesso'); hideModal(); location.reload();
    } else {
      alert(data.message || 'Erro');
    }
  });
}

function showLoginForm(){
  showModal(`
    <h3>Login</h3>
    <form id="login-form">
      <label>Email: <input name="email" type="email" required></label>
      <label>Senha: <input name="password" type="password" required></label>
      <button type="submit">Entrar</button>
    </form>
  `);
  document.getElementById('login-form').addEventListener('submit', async (ev)=>{
    ev.preventDefault();
    const fd = new FormData(ev.target);
    const payload = {email: fd.get('email'), password: fd.get('password')};
    const res = await fetch('/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
    if (res.status===200){
      const data = await res.json(); alert('Bem-vindo'); hideModal(); location.reload();
    } else {
      const err = await res.json(); alert(err.message || 'Erro ao logar');
    }
  });
}

// feedback floating
const fbBtn = document.getElementById('open-feedback');
const fbPopup = document.getElementById('feedback-popup');
fbBtn?.addEventListener('click', ()=>{ fbPopup.style.display='flex'; });
fbPopup?.querySelector('#fb-submit')?.addEventListener('click', async ()=>{
  const text = fbPopup.querySelector('#fb-comment').value;
  const like = fbPopup.querySelector('#fb-like-clicked') ? 1 : 0;
  await fetch('/comment',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text})});
  fbPopup.style.display='none';
  alert('Obrigado pelo feedback');
});

// fechar modals clicando fora
window.addEventListener('click', (e)=>{
  if (e.target.classList.contains('modal')) e.target.style.display='none';
});
