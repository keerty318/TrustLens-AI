const ctx = document.getElementById('purchaseChart');

if (ctx) {

    new Chart(ctx, {

        type: 'line',

        data: {

            labels: ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'],

            datasets: [

                {

                    label:'Purchases',

                    data:[40,52,48,63,58,70,82,78,90,94,102,110],

                    tension:.4

                },

                {

                    label:'Returns',

                    data:[8,10,7,11,9,13,10,14,11,12,10,9],

                    tension:.4

                }

            ]

        },

        options:{

            responsive:true,

            plugins:{

                legend:{

                    position:'top'

                }

            }

        }

    });

}