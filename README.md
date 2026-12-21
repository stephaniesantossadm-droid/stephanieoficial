# stephanieoficial.com.br

Site de Stephanie Santos, modelo comercial e criadora UGC em Goiânia.

- `public/` é o site pronto. O Render publica esta pasta, sem etapa de build.
- `gerar.py` guarda os textos, contatos, redes e medidas. Depois de editar, rode `python3 gerar.py`.
- `public/assets/` tem estilo, fotos, fontes e o script do baú 3D.
- `render.yaml` configura a hospedagem e os cabeçalhos de segurança.

## Google
- Analytics: coloque o ID `G-...` em `GA4_ID`, no topo de `gerar.py`, e gere de novo. Só mede quem aceita o aviso.
- Search Console: verifique o domínio por registro TXT na Cloudflare e envie `https://stephanieoficial.com.br/sitemap.xml`.

Eventos medidos: `contato_whatsapp`, `contato_email`, `visita_rede_social`, `abriu_pergunta`.
