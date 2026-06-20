const ctx = document.getElementById('healthChart');

if(ctx){

new Chart(ctx,{
    type:'line',
    data:{
        labels:[
            'May 10',
            'May 11',
            'May 12',
            'May 13',
            'May 14',
            'May 15',
            'May 16'
        ],
        datasets:[
        {
            label:'Heart Rate',
            data:[130,155,160,162,157,165,170],
            borderColor:'#ff6384',
            fill:false
        },
        {
            label:'Blood Sugar',
            data:[95,110,115,115,115,116,128],
            borderColor:'#36a2eb',
            fill:false
        },
        {
            label:'Weight',
            data:[45,55,58,57,58,59,60],
            borderColor:'#00a884',
            fill:false
        }
        ]
    },
    options:{
        responsive:true,
        maintainAspectRatio:false
    }
});
}