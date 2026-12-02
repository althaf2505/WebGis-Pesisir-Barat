param(
    [Parameter(Mandatory=$true, Position=0)]
    [string]$ScriptPath,
    [Parameter(ValueFromRemainingArguments=$true)]
    [string[]]$ScriptArgs
)

$OSGEO_ROOT = if (Test-Path "D:\QGISsig") { "D:\QGISsig" } else { "C:\Program Files\QGIS 3.44.13" }

$env:OSGEO4W_ROOT = $OSGEO_ROOT
$env:QGIS_PREFIX_PATH = "$OSGEO_ROOT/apps/qgis-ltr".Replace("\", "/")
$env:PATH = "$OSGEO_ROOT\apps\qgis-ltr\bin;$OSGEO_ROOT\apps\qt5\bin;$OSGEO_ROOT\bin;$OSGEO_ROOT\apps\Python312;$OSGEO_ROOT\apps\Python312\Scripts;C:\Windows\System32;C:\Windows"
$env:PYTHONPATH = "$OSGEO_ROOT\apps\qgis-ltr\python;$OSGEO_ROOT\apps\Python312\Lib\site-packages"
$env:GDAL_DATA = "$OSGEO_ROOT\apps\gdal\share\gdal"
$env:PROJ_DATA = "$OSGEO_ROOT\share\proj"
$env:QT_QPA_PLATFORM = "offscreen"
$env:QT_PLUGIN_PATH = "$OSGEO_ROOT\apps\qgis-ltr\qtplugins;$OSGEO_ROOT\apps\qt5\plugins"
$env:PYTHONUTF8 = "1"

& "$OSGEO_ROOT\apps\Python312\python.exe" $ScriptPath @ScriptArgs
exit $LASTEXITCODE
