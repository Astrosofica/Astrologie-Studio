# controle-temp.ps1  -  leest alleen, verandert niets.
#
# Doel: nagaan of de tijdelijke map waarin Astrologie Studio zichzelf uitpakt
# (%TEMP%\_MEIxxxxxx) is opgeruimd terwijl het programma draaide, en wie dat doet.
#
# Draaien: rechtermuisknop op dit bestand > "Uitvoeren met PowerShell",
# of in een PowerShell-venster:
#     powershell -ExecutionPolicy Bypass -File .\controle-temp.ps1
#
# De uitkomst komt ook in controle-temp-uitkomst.txt naast dit script, zodat je
# hem kunt terugsturen.

$uit = Join-Path $PSScriptRoot 'controle-temp-uitkomst.txt'
$regels = New-Object System.Collections.Generic.List[string]

function Zeg([string]$tekst) {
    Write-Host $tekst
    $null = $regels.Add($tekst)
}

function Kop([string]$tekst) {
    Zeg ''
    Zeg ('=== ' + $tekst + ' ' + ('=' * [Math]::Max(0, 60 - $tekst.Length)))
}

Zeg ('controle uitgevoerd: ' + (Get-Date).ToString('yyyy-MM-dd HH:mm:ss'))

# --------------------------------------------------------------------------- 1
Kop '1. Draait Astrologie Studio, en waar staat zijn uitgepakte map'

$procs = @(Get-Process | Where-Object { $_.ProcessName -like '*Astrologie*' })
if ($procs.Count -eq 0) {
    Zeg 'Nee, er draait geen Astrologie Studio op dit moment.'
    Zeg 'Start het programma en draai dit script nog eens: dan is de map hieronder te zien.'
} else {
    foreach ($p in $procs) {
        $start = 'onbekend'
        try { $start = $p.StartTime.ToString('yyyy-MM-dd HH:mm:ss') } catch { }
        Zeg ('proces: ' + $p.ProcessName + '  (id ' + $p.Id + ', gestart ' + $start + ')')
        try { Zeg ('  programma: ' + $p.Path) } catch { }

        $mei = $null
        try {
            $mei = @($p.Modules | Where-Object { $_.FileName -match '\\_MEI' } |
                     Select-Object -First 1 -ExpandProperty FileName)
        } catch {
            Zeg '  (de geladen bestanden zijn niet uit te lezen - probeer dit script als dezelfde gebruiker)'
        }
        if ($mei -and $mei.Count -gt 0) {
            # het pad is <iets>\_MEIxxxxxx\bestand.dll: knip af na _MEIxxxxxx
            $map = $mei[0]
            if ($mei[0] -match '^(.*\\_MEI[^\\]+)\\') { $map = $Matches[1] }
            Zeg ('  uitgepakt in: ' + $map)
            if (Test-Path -LiteralPath $map) {
                Zeg '  die map BESTAAT nog.'
            } else {
                Zeg '  die map BESTAAT NIET MEER  <-- dit is het probleem.'
            }
            foreach ($naam in @('efemeriden\seas_18.se1', 'efemeriden\semo_18.se1',
                                'efemeriden\sepl_18.se1', 'schil\static\index.html',
                                'data\plaatsen.json')) {
                $pad = Join-Path $map $naam
                if (Test-Path -LiteralPath $pad) {
                    Zeg ('    ' + $naam + ': aanwezig')
                } else {
                    Zeg ('    ' + $naam + ': WEG')
                }
            }
        } else {
            Zeg '  geen _MEI-map gevonden in de geladen bestanden van dit proces.'
        }
    }
}

# --------------------------------------------------------------------------- 2
Kop '2. Welke _MEI-mappen staan er nu in de tijdelijke map'

$temps = @($env:TEMP, $env:TMP, (Join-Path $env:LOCALAPPDATA 'Astrologie Studio\runtime')) |
         Where-Object { $_ } | Select-Object -Unique
foreach ($t in $temps) {
    Zeg ('map: ' + $t)
    if (-not (Test-Path -LiteralPath $t)) { Zeg '  (bestaat niet)'; continue }
    $mappen = @(Get-ChildItem -LiteralPath $t -Directory -Filter '_MEI*' -ErrorAction SilentlyContinue)
    if ($mappen.Count -eq 0) { Zeg '  geen _MEI-mappen'; continue }
    foreach ($m in $mappen) {
        $seas = Join-Path $m.FullName 'efemeriden\seas_18.se1'
        $merk = if (Test-Path -LiteralPath $seas) { 'efemeriden aanwezig' } else { 'efemeriden WEG' }
        $aantal = @(Get-ChildItem -LiteralPath $m.FullName -Recurse -Force -ErrorAction SilentlyContinue).Count
        Zeg ('  ' + $m.Name + '  gemaakt ' + $m.CreationTime.ToString('yyyy-MM-dd HH:mm') +
             '  laatst gewijzigd ' + $m.LastWriteTime.ToString('yyyy-MM-dd HH:mm') +
             '  bestanden: ' + $aantal + '  (' + $merk + ')')
    }
}

# --------------------------------------------------------------------------- 3
Kop '3. Opslagbeveraking (Storage Sense) - ruwe instellingen'

$ss = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\StorageSense\Parameters\StoragePolicy'
if (Test-Path $ss) {
    $eig = Get-ItemProperty -Path $ss
    foreach ($n in $eig.PSObject.Properties) {
        if ($n.Name -notlike 'PS*') { Zeg ('  ' + $n.Name + ' = ' + $n.Value) }
    }
    Zeg '  (01 = aan/uit van de hoofdschakelaar; de rest zijn termijnen in dagen)'
} else {
    Zeg '  geen StoragePolicy-sleutel: Opslagbeveraking is nooit aangezet op dit account.'
}

# --------------------------------------------------------------------------- 4
Kop '4. De ingebouwde schijfopruiming (taak SilentCleanup)'

foreach ($taak in @(
        @{ Pad = '\Microsoft\Windows\DiskCleanup\'; Naam = 'SilentCleanup' },
        @{ Pad = '\Microsoft\Windows\DiskFootprint\'; Naam = 'StorageSense' })) {
    try {
        $info = Get-ScheduledTaskInfo -TaskPath $taak.Pad -TaskName $taak.Naam -ErrorAction Stop
        $tk = Get-ScheduledTask -TaskPath $taak.Pad -TaskName $taak.Naam -ErrorAction Stop
        Zeg ('  ' + $taak.Naam + ': ingesteld=' + $tk.State +
             '  laatst gedraaid=' + $info.LastRunTime +
             '  uitslag=' + $info.LastTaskResult)
        Zeg ('    volgende keer: ' + $info.NextRunTime)
    } catch {
        Zeg ('  ' + $taak.Naam + ': niet gevonden of niet uit te lezen.')
    }
}

# --------------------------------------------------------------------------- 5
Kop '5. Het foutenlog van het programma'

$logs = @(
    (Join-Path $env:USERPROFILE 'astrologie-horoscopen\staat\fouten.log'),
    (Join-Path $env:USERPROFILE 'astrologie-horoscopen\fouten.log')
)
$gevonden = $false
foreach ($log in $logs) {
    if (-not (Test-Path -LiteralPath $log)) { continue }
    $gevonden = $true
    $bestand = Get-Item -LiteralPath $log
    Zeg ('  ' + $log)
    Zeg ('    gewijzigd ' + $bestand.LastWriteTime.ToString('yyyy-MM-dd HH:mm') +
         '  grootte ' + [Math]::Round($bestand.Length / 1024) + ' kB')
    $inhoud = @(Get-Content -LiteralPath $log -ErrorAction SilentlyContinue)
    $treffers = @($inhoud | Select-String -SimpleMatch 'seas_18.se1' -ErrorAction SilentlyContinue)
    Zeg ('    regels met seas_18.se1: ' + $treffers.Count)
    $stempels = @($inhoud | Select-String -Pattern '^=== ' -ErrorAction SilentlyContinue)
    if ($stempels.Count -gt 0) {
        Zeg ('    eerste fout: ' + $stempels[0].Line)
        Zeg ('    laatste fout: ' + $stempels[$stempels.Count - 1].Line)
        Zeg ('    aantal foutblokken in dit bestand: ' + $stempels.Count)
    }
}
if (-not $gevonden) { Zeg '  geen fouten.log gevonden bij de horoscopen.' }

# --------------------------------------------------------------------------- 6
Kop '6. Machine'

Zeg ('  Windows: ' + (Get-CimInstance Win32_OperatingSystem).Caption + ' build ' +
     [System.Environment]::OSVersion.Version)
$op = (Get-CimInstance Win32_OperatingSystem)
Zeg ('  opgestart: ' + $op.LastBootUpTime)
try {
    Zeg ('  vrije ruimte op C: ' + [Math]::Round((Get-PSDrive C -ErrorAction Stop).Free / 1GB, 1) + ' GB')
} catch {
    Zeg '  vrije ruimte op C: niet uit te lezen.'
}

try {
    $det = @(Get-MpThreatDetection -ErrorAction Stop)
    Zeg ('  Defender-detecties: ' + $det.Count)
    foreach ($d in $det | Select-Object -First 5) {
        Zeg ('    ' + $d.InitialDetectionTime + '  ' + $d.Resources)
    }
} catch {
    Zeg '  Defender-geschiedenis niet uit te lezen.'
}

# --------------------------------------------------------------------------- uit
try {
    $regels | Set-Content -LiteralPath $uit -Encoding UTF8
    Write-Host ''
    Write-Host ('Uitkomst bewaard in: ' + $uit)
} catch {
    Write-Host ''
    Write-Host 'De uitkomst kon niet naar een bestand geschreven worden; kopieer de tekst hierboven.'
}
Write-Host 'Klaar. Dit script heeft niets veranderd.'
