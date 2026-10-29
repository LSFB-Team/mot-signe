<script>
    import DownloadExtension from '$lib/components/navigation/download_extension.svelte'
</script>


<div class="row dashboard gap-4">
    <div class="row">
        <div class="col-lg-4 col-12">
            <div class="card mb-4">
                <h5 class="card-header">Mes signes</h5>
                <div class="card-body">
                    <img class="dashboard-image" src="/images/consulter.svg" alt="Consulter">
                    <p class="card-text mb-4">
                        <strong>MoSi</strong> vous permet d'enregistrer votre propre
                        vocabulaire. Sur cette page vous pourrez enregistrer des
                        signes, leur associer des traductions, les partager ou les
                        modifier.
                    </p>
                    <div class="text-center">
                        <a href="/signs/me" class="btn btn-primary"
                        >Voir mes signes</a
                        >
                    </div>
                </div>
            </div>
        </div>
        <div class="col-lg-4 col-12">
            <div class="card mb-4">
                <h5 class="card-header">Recherche</h5>
                <div class="card-body">
                    <img class="dashboard-image" src="/images/collaborer.svg" alt="Collaborer">
                    <p class="card-text mb-4">
                        La page de recherche vous permettra de trouver la
                        traduction en <abbr
                            title="langue des signes de Belgique francophone"
                    >LSFB</abbr
                    >
                        d'un mot français. La recherche s'effectue sur tous les lexiques
                        publics disponibles ainsi que vos lexiques privés !
                    </p>
                    <div class="text-center">
                        <a href="/lexicons" class="btn btn-primary"
                        >Accéder à la recherche</a
                        >
                    </div>
                </div>
            </div>
        </div>
        <div class="col-lg-4 col-12">
            <div class="card mb-4">
                <h5 class="card-header">Lexiques</h5>
                <div class="card-body">
                    <img class="dashboard-image" src="/images/créer.svg" alt="Créer">
                    <p class="card-text mb-4">
                        Les lexiques vous permettent de collaborer avec d'autres
                        utilisateurs en partageant du vocabulaire. Cette page
                        vous permettra de créer un lexique, d'en rejoindre un ou
                        de les consulter.
                    </p>
                    <div class="text-center">
                        <a href="/lexicons/me" class="btn btn-primary"
                        >Mes lexiques</a
                        >
                    </div>
                </div>
            </div>
        </div>
    </div>

    <DownloadExtension/>
</div>


<style>
    .dashboard-image {
        display: block;
        margin: 0 auto;
        min-width: 10rem;
        max-width: 24rem;
        aspect-ratio: 1;
        object-fit: contain;
    }

    @media (max-width: 992px) {
        .dashboard {
            flex-direction: column-reverse;
        }
    }
</style>

