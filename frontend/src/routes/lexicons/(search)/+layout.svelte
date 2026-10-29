<script>
    let { children } = $props();
</script>

<ul class="nav nav-tabs">
    <li class="nav-item">
        <a class="nav-link active" href="/lexicons">Recherche</a>
    </li>
    <!--
    <li class="nav-item">
        <a class="nav-link" href="/src/routes/lexicons/by-letters">A - Z</a>
    </li>
    -->
</ul>
{@render children()}
