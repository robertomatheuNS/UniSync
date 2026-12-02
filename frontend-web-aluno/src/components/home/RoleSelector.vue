<script setup>
import { authUrl } from '@/utils/authUrl'
</script>

<template>
  <footer class="home-footer">
    <strong>Primeiro acesso?</strong>
    <nav aria-label="Cadastro por perfil">
      <a :href="authUrl('/cadastro/aluno/')">Sou aluno ↗</a>
      <a :href="authUrl('/cadastro/professor/')">Sou professor ↗</a>
    </nav>
  </footer>
</template>
