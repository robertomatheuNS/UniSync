<script setup>
import { authUrl } from '@/utils/authUrl'
</script>

<template>
  <header class="home-header">
    <span>Portal acadêmico</span>
    <a :href="authUrl('/login/')">Entrar ↗</a>
  </header>
  <main class="home-main">
    <video class="home-logo" poster="/home/logo.jpg" aria-label="UniSync" autoplay muted loop playsinline>
      <source src="/home/unisync.mp4" type="video/mp4" media="(prefers-reduced-motion: no-preference)">
    </video>
    <h1 class="home-title">Veja na <em>prática.</em></h1>
    <p>Acompanhe suas turmas, descubra oportunidades e organize as tarefas da semana.</p>
    <div class="home-actions">
      <a class="home-primary" :href="authUrl('/cadastro/')">Criar minha conta</a>
      <a :href="authUrl('/login/')">Já tenho conta ↗</a>
    </div>
  </main>
</template>
